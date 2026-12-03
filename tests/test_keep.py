"""Keep parts: the traced expansion is the same as the plain one, the record takes the prompt apart into the
picks that made it, and kept parts give a template whose other parts still vary."""

import json
import os
import random

import _helpers  # noqa: F401
import pytest

from kdx_wildcard_studio import api, keep, wildcards
from kdx_wildcard_studio.store import Store
from kdx_wildcard_studio.wildcard_engine import Library

STARTER = os.path.join(_helpers.ROOT, "starter_wildcards")

LIB = {
    "person/hair": ["long and dark", "short and red", "2::grey curls"],
    "person/expression_positive": ["smiling", "laughing"],
    "person/expression_negative": ["tired", "annoyed"],
    "core/mood": ["quiet", "bright"],
    "core/mood_somber": ["heavy", "grey"],
    "core/medium": ["a photo of __core/gear__", "a painting"],
    "core/gear": ["a Leica", "a phone"],
    "clothing/top": ["a {red|blue} shirt", "a coat"],
    "core/place": ["a kitchen", "a street"],
    "core/light_sky": ["low sun", "overcast"],
    "templates/portrait": [
        "__core/medium__. Her hair is __person/hair__, {3::her expression is {__person/expression_positive__}. "
        "The mood is {__core/mood__}|her expression is {__person/expression_negative__}. The mood is "
        "{__core/mood_somber__}}. She wears __clothing/top__ in __core/place__, {__core/light_sky__|}.",
        "a second line with __person/hair__",
    ],
}


def lib():
    return Library.from_mapping(LIB)


# ------------------------------------------------------------------ the same picks as without a record


def test_trace_gives_the_same_text_for_every_seed():
    lb = lib()
    texts = ["__templates/portrait__", "{2$$ and $$a|b|__person/hair__}", "{1-3$$__person/hair__}",
             "x \\{literal\\} __missing/pool__ {a|{b|{c|d}}} {|e}", "__person/*__ __hair__"]
    for text in texts:
        for seed in range(300):
            assert lb.expand(text, seed, trace=True).text == lb.expand(text, seed).text, (text, seed)


def test_trace_matches_on_the_starter_library():
    """The bundled library: every template, many seeds, the same text and a record that passes its checks."""
    lb = Library.from_dirs([STARTER])
    names = [k for k in lb.keys() if k.startswith("templates/")]
    assert names
    rng = random.Random(1)
    for key in names:
        for _ in range(25):
            seed = rng.randrange(2**31)
            plain = lb.expand(f"__{key}__", seed).text
            d = keep.decompose(lb, f"__{key}__", seed)
            assert d.prompt == plain
            assert d.reliable(lb), (key, seed)


def test_store_run_seed_gives_the_stored_prompt(tmp_path):
    """What a run stores (template + seed) takes apart into exactly the prompt of that run."""
    lb = lib()
    store = Store(str(tmp_path), seed_fn=_helpers.SeqSeeds())
    store.save_config(_helpers.cfg(("people", [("portrait", 3)])))
    res = store.run(lambda token, seed: lb.expand(token, seed).text)
    d = keep.decompose(lb, f"__templates/{res.plan.template}__", res.plan.seed)
    assert d.prompt == res.prompt
    assert keep.compare(res.prompt, d.prompt) is True


# ------------------------------------------------------------------ the record


def _find(d, name):
    return [p for p in d.walk() if p.kind == "token" and p.name == name]


def _seed_with(lb, text, want):
    for seed in range(2000):
        if all(w in lb.expand(text, seed).text for w in want):
            return seed
    raise AssertionError(want)


def test_parts_cover_the_prompt_and_nest():
    lb = lib()
    seed = _seed_with(lb, "__templates/portrait__", ["photo of", "expression"])
    d = keep.decompose(lb, "__templates/portrait__", seed)
    assert d.text_of(d.root) == d.prompt
    gear = _find(d, "core/gear")[0]
    medium = _find(d, "core/medium")[0]
    assert medium.id in d.ancestors(gear.id)  # a value with a wildcard inside: the whole or only its part
    # the expression chosen inside the outer option stays a part of its own
    expr = [p for p in d.walk() if p.kind == "token" and "expression" in p.name]
    assert len(expr) == 1


def test_keeping_the_expression_keeps_its_option_and_varies_the_mood():
    lb = lib()
    seed = _seed_with(lb, "__templates/portrait__", ["expression is smiling"])
    d = keep.decompose(lb, "__templates/portrait__", seed)
    expr = _find(d, "person/expression_positive")[0]
    t = d.render([expr.id])
    assert "her expression is smiling" in t
    assert "__core/mood__" in t and "mood_somber" not in t  # the option is kept, the mood still varies
    assert "__person/hair__" in t  # the rest stays wildcards
    moods = {lb.expand(t, s).text.split("The mood is ")[1].split(".")[0] for s in range(40)}
    assert moods == {"quiet", "bright"}


def test_keeping_a_part_of_a_value_keeps_the_line_it_came_from():
    lb = lib()
    seed = _seed_with(lb, "__templates/portrait__", ["photo of a Leica"])
    d = keep.decompose(lb, "__templates/portrait__", seed)
    gear = _find(d, "core/gear")[0]
    medium = _find(d, "core/medium")[0]
    only_gear = d.render([gear.id])
    assert only_gear.startswith("a photo of a Leica.")
    whole = d.render([medium.id])
    assert whole.startswith("a photo of a Leica.")
    # the template line chosen by the seed is kept too: never "a second line"
    for s in range(30):
        assert lb.expand(only_gear, s).text.startswith("a photo of a Leica.")


def test_no_locks_gives_back_the_input_and_all_leaves_the_prompt():
    lb = lib()
    for seed in range(50):
        d = keep.decompose(lb, "__templates/portrait__", seed)
        assert d.render([]) == "__templates/portrait__"
        assert lb.expand(d.render(d.leaves()), 999).text == d.prompt
        assert d.reliable(lb)


def test_literal_text_is_escaped():
    lb = Library.from_mapping({"x": ["half | off {b|b}"], "y": ["one", "two"]})
    d = keep.decompose(lb, "__x__ \\{lit\\} __y__", 3)
    x = _find(d, "x")[0]
    t = d.render([x.id])
    assert d.prompt.startswith("half | off b {lit} ")
    assert lb.expand(t, 1).text.startswith("half | off b {lit} ")
    assert t.endswith("__y__")


def test_empty_option_keeps_its_place():
    lb = Library.from_mapping({"y": ["one", "two"]})
    seed = next(s for s in range(200) if lb.expand("A{x|}B __y__", s).text.startswith("AB"))
    d = keep.decompose(lb, "A{x|}B __y__", seed)
    y = _find(d, "y")[0]
    t = d.render([y.id])
    assert t.startswith("A{x|}B ")  # the empty pick was not lost


def test_redundant_and_unknown_locks_are_dropped():
    lb = lib()
    seed = _seed_with(lb, "__templates/portrait__", ["photo of"])
    d = keep.decompose(lb, "__templates/portrait__", seed)
    gear = _find(d, "core/gear")[0]
    medium = _find(d, "core/medium")[0]
    assert d.clean_locks([gear.id, medium.id, 0, 9999, "x"]) == {medium.id}


def test_groups():
    assert keep.group_of("person/hair") == "face"
    assert keep.group_of("person/expression_positive") == "face"
    assert keep.group_of("person/age_band") == "body"
    assert keep.group_of("clothing/portrait") == "clothing"
    assert keep.group_of("pose/city_scene") == "pose"
    assert keep.group_of("core/camera_angle_face") == "camera"
    assert keep.group_of("core/light_sky") == "scene"
    assert keep.group_of("core/mood") == "style"
    lb = lib()
    d = keep.decompose(lb, "__templates/portrait__", _seed_with(lb, "__templates/portrait__", ["photo of"]))
    g = {x["id"]: x["ids"] for x in d.groups()}
    assert set(g["person"]) == set(g["face"]) | set(g.get("body", []))
    assert "camera" in g  # core/gear inside core/medium: a part of its own


def test_changed_library_is_reported():
    lb = lib()
    d = keep.decompose(lb, "__templates/portrait__", 5)
    other = Library.from_mapping({**LIB, "person/hair": ["blue"]})
    d2 = keep.decompose(other, "__templates/portrait__", 5)
    assert keep.compare(d.prompt, d2.prompt) is False
    assert keep.compare("", d2.prompt) is None


# ------------------------------------------------------------------ REST


@pytest.fixture
def server(tmp_path, monkeypatch):
    root = tmp_path / "wc"
    for key, lines in LIB.items():
        path = root / (key + ".txt")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    (root / "templates" / "nsfw_x.txt").write_text("__person/hair__\n", encoding="utf-8")
    store = Store(str(tmp_path / "data"), seed_fn=_helpers.SeqSeeds())
    monkeypatch.setattr(wildcards, "_dirs_provider", lambda: [str(root)])
    return store


def _post(fn, store, body):
    return fn(store, json.dumps(body).encode())


def test_rest_take_apart_and_build(server):
    lb = wildcards.library()
    prompt = lb.expand("__templates/portrait__", 11).text
    st, d = _post(api.post_keep, server, {"template": "portrait", "seed": 11, "expected": prompt})
    assert st == 200 and d["matches"] is True and d["reliable"] is True and d["prompt"] == prompt
    assert d["tree"]["segs"][0]["kind"] == "token"  # the template token, its line inside
    ids = next(g["ids"] for g in d["groups"] if g["id"] == "face")
    st, b = _post(api.post_keep_build, server, {"template": "portrait", "seed": 11, "locks": ids,
                                                "fingerprint": d["fingerprint"], "count": 4})
    assert st == 200 and len(b["samples"]) == 4
    assert b["template"] != "__templates/portrait__"
    st, b = _post(api.post_keep_build, server, {"template": "portrait", "seed": 11, "locks": ids,
                                                "fingerprint": "stale"})
    assert st == 400 and "changed" in b["error"]


def test_rest_mismatch_and_own_text(server):
    st, d = _post(api.post_keep, server, {"template": "portrait", "seed": 11, "expected": "something else"})
    assert st == 200 and d["matches"] is False
    st, d = _post(api.post_keep, server, {"text": "a cat, __person/hair__", "seed": 3})
    assert st == 200 and d["matches"] is None and d["prompt"].startswith("a cat, ")


def test_rest_nsfw_and_missing_seed(server):
    st, d = _post(api.post_keep, server, {"template": "nsfw_x", "seed": 1})
    assert st == 400 and "NSFW" in d["error"]
    st, d = _post(api.post_keep, server, {"template": "portrait"})
    assert st == 400 and "seed" in d["error"]


def test_rest_save_takes_a_line(server):
    st, d = _post(api.post_builder_save, server, {"name": "kept_one", "text": "a \\{x\\} and __person/hair__"})
    assert st == 200, d
    path = os.path.join(wildcards.resolve_dirs()[0][0], "templates", "kept_one.txt")
    with open(path, encoding="utf-8") as f:
        assert f.read().strip() == "a \\{x\\} and __person/hair__"


def test_nsfw_rule_counts_every_word_of_the_name():
    """Any word of the name (split at / _ - .) that starts with nsfw, akt or sheer makes it NSFW."""
    for name in ["nsfw_detail", "akt_back", "sheer_duo", "outdoor_nsfw", "sport_nsfw", "atelier_nsfw",
                 "templates/akt", "packs/x/nsfw_a", "street-akt", r"a\sheer"]:
        assert wildcards.is_excluded(name), name
    for name in ["portrait_woman", "lounge_woman", "architecture", "backdrop", "street_woman", ""]:
        assert not wildcards.is_excluded(name), name


def test_rest_hides_a_template_with_nsfw_at_the_end(server, tmp_path):
    root = wildcards.resolve_dirs()[0][0]
    with open(os.path.join(root, "templates", "outdoor_nsfw.txt"), "w", encoding="utf-8") as f:
        f.write("__person/hair__\n")
    st, d = _post(api.post_keep, server, {"template": "outdoor_nsfw", "seed": 1})
    assert st == 400 and "NSFW" in d["error"]
    assert "outdoor_nsfw" not in api.get_templates(server)[1]["templates"]


# ------------------------------------------------------------------ replacing parts with other wildcards


def test_swap_puts_other_wildcards_in_place_and_keeps_the_choice_around():
    lb = lib()
    seed = _seed_with(lb, "__templates/portrait__", ["photo of a Leica", "expression is smiling"])
    d = keep.decompose(lb, "__templates/portrait__", seed)
    medium = _find(d, "core/medium")[0]
    expr = _find(d, "person/expression_positive")[0]
    t = d.render([], {medium.id: "a {watercolour|ink} drawing", expr.id: "__core/mood__"})
    assert t.startswith("a {watercolour|ink} drawing. Her hair is __person/hair__, her expression is __core/mood__.")
    assert "a second line" not in t  # the template line stays the one the seed picked
    for s in range(20):
        text = lb.expand(t, s).text
        assert text.split(".")[0] in ("a watercolour drawing", "a ink drawing")


def test_swap_and_lock_do_not_overlap_and_empty_drops_the_part():
    lb = lib()
    seed = _seed_with(lb, "__templates/portrait__", ["photo of a Leica"])
    d = keep.decompose(lb, "__templates/portrait__", seed)
    gear = _find(d, "core/gear")[0]
    medium = _find(d, "core/medium")[0]
    assert d.clean_swaps({gear.id: "x"}, [medium.id]) == {}  # inside a kept part
    assert d.clean_swaps({medium.id: "x", gear.id: "y", "bad": "z", 0: "r"}, []) == {medium.id: "x"}
    assert d.render([gear.id], {medium.id: "a sketch"}).startswith("a sketch.")  # the lock inside the swap goes
    assert d.render([], {medium.id: ""}).startswith(". Her hair is")
    assert d.render([], {medium.id: "two\nlines"}).startswith("two lines.")


def test_append_adds_text_at_the_end():
    lb = lib()
    d = keep.decompose(lb, "__templates/portrait__", 3)
    t = d.render([], None, "  in the style of __core/medium__ \n")
    assert t == "__templates/portrait__ in the style of __core/medium__"


def test_rest_build_with_swaps_and_append(server):
    st, d = _post(api.post_keep, server, {"template": "portrait", "seed": 11})
    hair = next(n for n in _walk_view(d["tree"]) if n["src"] == "__person/hair__")
    st, b = _post(api.post_keep_build, server, {"template": "portrait", "seed": 11, "locks": [],
                                                "swaps": {str(hair["id"]): "__core/place__"}, "append": "by night"})
    assert st == 200 and "Her hair is __core/place__" in b["template"] and b["template"].endswith(" by night")
    assert b["swaps"] == {str(hair["id"]): "__core/place__"}


def _walk_view(n):
    yield n
    for s in n["segs"]:
        if isinstance(s, dict) and s["kind"] != "text":
            yield from _walk_view(s)


# ------------------------------------------------------------------ pieces of plain text


def test_pieces_split_at_punctuation_and_join_back():
    for text in [". It shows a woman, red shoes, 4:5. ", "a 1.5 m wall. ", " lead", "", "a, b; c! d? e:f\nnext"]:
        ps = keep.pieces(text)
        assert "".join(a + c + t for a, c, t in ps) == text
    assert [c for _a, c, _t in keep.pieces("a woman, red shoes, 4:5.")] == ["a woman", "red shoes", "4:5"]


def test_replace_a_piece_of_plain_text_with_wildcards():
    lb = lib()
    d = keep.decompose(lb, "a woman in a red coat, standing in rain, __core/place__", 1)
    tv = d.view()["segs"][0]
    assert tv["kind"] == "text" and [p["core"] for p in tv["pieces"]] == ["a woman in a red coat", "standing in rain"]
    key = tv["pieces"][0]["id"]
    t = d.render([], {key: "__clothing/top__"})
    assert t == "__clothing/top__, standing in rain, __core/place__"
    assert d.render([], {key: ""}).startswith(", standing in rain")


def test_text_piece_inside_a_template_line_keeps_that_line():
    lb = lib()
    seed = _seed_with(lb, "__templates/portrait__", ["Her hair is"])
    d = keep.decompose(lb, "__templates/portrait__", seed)
    line = next(p for p in d.walk() if p.kind == "token" and p.name == "templates/portrait")
    si = next(i for i, s in enumerate(line.segs) if isinstance(s, str) and "Her hair is" in s)
    k = next(i for i, (_a, c, _t) in enumerate(keep.pieces(line.segs[si])) if c.startswith("Her hair is"))
    t = d.render([], {f"{line.id}.{si}.{k}": "Her hair is __core/place__"})
    assert "Her hair is __core/place__" in t and "a second line" not in t
    assert "__person/hair__" not in t.split("Her hair is __core/place__")[0][-20:]


def test_bad_text_keys_are_dropped():
    lb = lib()
    d = keep.decompose(lb, "plain words, more", 1)
    assert d.clean_swaps({"0.0.9": "x", "0.5.0": "x", "a.b.c": "x", "0.0.0": "ok"}, []) == {"0.0.0": "ok"}


# ------------------------------------------------------------------ marked text, the rest left out

PLAIN = "The image is a photo. She is wearing a linen tunic, standing in __core/place__, soft light, 4:5."


def _ids(d):
    return {p["core"]: p["id"] for s in d.view()["segs"] if s["kind"] == "text" for p in s["pieces"] if p["core"]}


def test_drop_text_keeps_marked_text_and_the_wildcards():
    lb = lib()
    d = keep.decompose(lb, PLAIN, 1)
    ids = _ids(d)
    t = d.render([], None, "", [ids["She is wearing a linen tunic"], ids["4:5"]], True)
    assert t == "She is wearing a linen tunic, __core/place__, 4:5."
    assert d.render([], None, "", [], True) == "__core/place__"
    assert d.render([], None, "", [ids["4:5"]], False) == PLAIN  # marks alone change nothing in plain text


def test_drop_text_with_a_replacement_and_a_template_line():
    lb = lib()
    d = keep.decompose(lb, PLAIN, 1)
    ids = _ids(d)
    t = d.render([], {ids["soft light"]: "__core/light_sky__"}, "in the rain", [], True)
    assert t == "__core/place__, __core/light_sky__ in the rain"
    seed = _seed_with(lb, "__templates/portrait__", ["Her hair is"])
    d = keep.decompose(lb, "__templates/portrait__", seed)
    t = d.render([], None, "", [], True)
    assert "Her hair is" not in t and "__person/hair__" in t and "a second line" not in t
    # the picks inside the option group are untouched: the option group still varies
    assert "{3::her expression is" in t


def test_marks_pin_the_template_line():
    lb = lib()
    seed = _seed_with(lb, "__templates/portrait__", ["Her hair is"])
    d = keep.decompose(lb, "__templates/portrait__", seed)
    line = next(p for p in d.walk() if p.kind == "token" and p.name == "templates/portrait")
    key = next(f"{line.id}.{si}.{k}" for si, s in enumerate(line.segs) if isinstance(s, str)
               for k, (_a, c, _t) in enumerate(keep.pieces(s)) if c.startswith("Her hair is"))
    t = d.render([], None, "", [key])
    assert "Her hair is __person/hair__" in t and t != "__templates/portrait__"


def test_tidy():
    assert keep.tidy(" , a, , b . , c,  ") == "a, b. c"


def test_tidy_leaves_wildcard_syntax_alone():
    t = r" , {3::a, , b|c :: d}  , __x/y__ ,, \{lit\} ."
    assert keep.tidy(t) == r"{3::a, , b|c :: d}, __x/y__, \{lit\}."
