# =============================================================================
# HYDRA-UMC-VLA-ENGINE - tests/test_pure_edges_coverage.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Failures, limits and hostile input of the pure helpers: the Ed25519 point decoding and verification, the rotation and shadow configuration files,
the comparison of action sequences, the shadow log and the probe of the model weights."""
from __future__ import annotations

import dataclasses
import enum
import json
import math
import os
import threading
import urllib.error
import urllib.request

import pytest

from hydra_umc_vla_engine import ed25519_pure as ed
from hydra_umc_vla_engine import model_weights as mw
from hydra_umc_vla_engine import rotation_policy as rp
from hydra_umc_vla_engine import shadow as sh
from hydra_umc_vla_engine.api import VlaEngineServer, _json_default
from hydra_umc_vla_engine.rotation import Quaternion

SEED = bytes(range(32))


# --- Ed25519 -----------------------------------------------------------------

def test_recover_x_refuses_a_y_outside_the_field():
    assert ed._recover_x(ed._P, 0) is None
    assert ed._recover_x(ed._P + 5, 1) is None


def test_recover_x_of_the_identity_point_depends_on_the_sign_bit():
    assert ed._recover_x(1, 0) == 0
    assert ed._recover_x(1, 1) is None


def test_recover_x_finds_no_root_for_some_y():
    # About half of the values of y give a square with no root: they are not points of the curve.
    missing = [y for y in range(2, 40) if ed._recover_x(y, 0) is None]
    assert missing
    assert all(ed._decompress(y.to_bytes(32, "little")) is None for y in missing)


def test_decompress_refuses_a_wrong_length():
    assert ed._decompress(b"\x00" * 31) is None
    assert ed._decompress(b"\x00" * 33) is None
    assert ed._decompress(b"") is None


def test_expand_refuses_a_seed_of_the_wrong_size():
    for size in (0, 31, 33):
        with pytest.raises(ValueError, match="32 bytes"):
            ed.public_key(bytes(size))
        with pytest.raises(ValueError, match="32 bytes"):
            ed.sign(bytes(size), b"message")


def test_verify_refuses_wrong_sizes_and_undecodable_points():
    public = ed.public_key(SEED)
    signature = ed.sign(SEED, b"message")
    assert ed.verify(public, b"message", signature)
    assert not ed.verify(public[:-1], b"message", signature)
    assert not ed.verify(public, b"message", signature[:-1])
    assert not ed.verify(public, b"message", signature + b"\x00")
    bad_point = next(y for y in range(2, 40) if ed._recover_x(y, 0) is None).to_bytes(32, "little")
    assert not ed.verify(bad_point, b"message", signature)
    assert not ed.verify(public, b"message", bad_point + signature[32:])


def test_verify_requires_a_canonical_s():
    public = ed.public_key(SEED)
    signature = ed.sign(SEED, b"message")
    s = int.from_bytes(signature[32:], "little")
    assert s < ed._Q
    for value in (s + ed._Q, ed._Q, 2**256 - 1):
        forged = signature[:32] + value.to_bytes(32, "little")
        assert not ed.verify(public, b"message", forged)


def test_verify_refuses_a_tampered_message_and_a_flipped_bit():
    public = ed.public_key(SEED)
    signature = ed.sign(SEED, b"message")
    assert not ed.verify(public, b"messagE", signature)
    for index in (0, 31, 32, 63):
        broken = bytearray(signature)
        broken[index] ^= 1
        assert not ed.verify(public, b"message", bytes(broken))


# --- rotation ----------------------------------------------------------------

def test_a_quaternion_with_no_length_has_no_orientation():
    with pytest.raises(ValueError, match="no length"):
        Quaternion(0.0, 0.0, 0.0, 0.0).normalized()
    with pytest.raises(ValueError, match="no length"):
        Quaternion(math.inf, 0.0, 0.0, 0.0).normalized()
    with pytest.raises(ValueError, match="no length"):
        Quaternion(math.nan, 0.0, 0.0, 0.0).normalized()


def test_euler_at_the_poles_folds_the_roll_into_the_yaw():
    half = math.sqrt(0.5)
    up = Quaternion(half, 0.0, half, 0.0).to_euler()
    down = Quaternion(half, 0.0, -half, 0.0).to_euler()
    assert up[0] == 0.0 and up[1] == pytest.approx(math.pi / 2)
    assert down[0] == 0.0 and down[1] == pytest.approx(-math.pi / 2)


def test_blend_takes_the_shorter_arc_and_the_end_points():
    start = Quaternion.identity()
    flipped = Quaternion(-1.0, 0.0, 0.0, 0.0)
    middle = start.blend(flipped, 0.5)
    assert middle.w == pytest.approx(1.0)
    assert start.blend(Quaternion(0.0, 1.0, 0.0, 0.0), 0.0) == start.normalized()
    assert start.blend(Quaternion(0.0, 1.0, 0.0, 0.0), 1.0).x == pytest.approx(1.0)


# --- rotation policy ---------------------------------------------------------

def write(path, content):
    path.write_text(content if isinstance(content, str) else json.dumps(content), encoding="utf-8")
    return path


def test_rotation_policy_defaults_without_a_file(monkeypatch):
    monkeypatch.delenv(rp.CONFIG_ENV, raising=False)
    assert rp.load_rotation_policy() == rp.RotationPolicy("quaternion", "base")


def test_rotation_policy_reads_the_environment_and_normalizes_text(tmp_path, monkeypatch):
    monkeypatch.setenv(rp.CONFIG_ENV, str(write(tmp_path / "c.json", {"rotation": {"integration": " EULER ", "frame": "Tool"}})))
    assert rp.load_rotation_policy() == rp.RotationPolicy("euler", "tool")


@pytest.mark.parametrize("content", [
    "not json", "", "[]", '"text"', "null", '{"rotation": []}', '{"rotation": "x"}',
    '{"rotation": {"integration": 5}}', '{"rotation": {"frame": null}}',
    '{"rotation": {"integration": "spin"}}', '{"rotation": {"frame": "world"}}',
    '{"rotation": {"integration": ""}}',
])
def test_rotation_policy_refuses_hostile_files(tmp_path, content):
    with pytest.raises(rp.RotationConfigError):
        rp.load_rotation_policy(write(tmp_path / "c.json", content))


def test_rotation_policy_refuses_a_missing_file_and_a_directory(tmp_path):
    with pytest.raises(rp.RotationConfigError, match="cannot read"):
        rp.load_rotation_policy(tmp_path / "missing.json")
    with pytest.raises(rp.RotationConfigError, match="cannot read"):
        rp.load_rotation_policy(tmp_path)


def test_rotation_policy_ignores_unknown_keys_and_an_absent_section(tmp_path):
    assert rp.load_rotation_policy(write(tmp_path / "a.json", {"other": 1})) == rp.RotationPolicy()
    assert rp.load_rotation_policy(write(tmp_path / "b.json", {"rotation": {"extra": 1}})) == rp.RotationPolicy()


# --- shadow ------------------------------------------------------------------

def action(value=0.0):
    return [value] * 7


def test_shadow_policy_defaults_and_environment(tmp_path, monkeypatch):
    monkeypatch.delenv(sh.CONFIG_ENV, raising=False)
    assert sh.load_shadow_policy() == sh.ShadowPolicy()
    monkeypatch.setenv(sh.CONFIG_ENV, str(write(tmp_path / "c.json", {"shadow": {"enabled": True, "log_file": "x.log"}})))
    assert sh.load_shadow_policy() == sh.ShadowPolicy(True, "x.log")


@pytest.mark.parametrize("content", [
    "not json", "", "[]", "null", '{"shadow": []}', '{"shadow": 3}', '{"shadow": null}',
    '{"shadow": {"enabled": "yes"}}', '{"shadow": {"enabled": 1}}', '{"shadow": {"log_file": 5}}',
    '{"shadow": {"log_file": null}}',
])
def test_shadow_policy_refuses_hostile_files(tmp_path, content):
    with pytest.raises(sh.ShadowError):
        sh.load_shadow_policy(write(tmp_path / "c.json", content))


def test_shadow_policy_refuses_a_missing_file(tmp_path):
    with pytest.raises(sh.ShadowError, match="cannot read"):
        sh.load_shadow_policy(tmp_path / "missing.json")


def test_shadow_policy_without_a_section_is_the_default(tmp_path):
    assert sh.load_shadow_policy(write(tmp_path / "c.json", {})) == sh.ShadowPolicy()


@pytest.mark.parametrize("value", [None, 5, "text", {}, [], ()])
def test_compare_refuses_what_is_not_a_non_empty_list(value):
    with pytest.raises(sh.ShadowError, match="non-empty JSON array"):
        sh.compare_actions(value, [action()])
    with pytest.raises(sh.ShadowError, match="non-empty JSON array"):
        sh.compare_actions([action()], value)


def test_compare_refuses_too_many_steps():
    with pytest.raises(sh.ShadowError, match="exceed the limit"):
        sh.compare_actions([action()] * (sh.MAX_STEPS + 1), [action()])
    assert sh.compare_actions([action()] * sh.MAX_STEPS, [action()])["compared_steps"] == 1


@pytest.mark.parametrize("step", [[0.0] * 6, [0.0] * 8, "abcdefg", 7, None, {}])
def test_compare_refuses_a_step_that_is_not_seven_numbers(step):
    with pytest.raises(sh.ShadowError, match="expected 7 numbers"):
        sh.compare_actions([step], [action()])


@pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf, True, False, "1", None, [1], 1j])
def test_compare_refuses_a_value_that_is_not_a_finite_number(bad):
    step = action()
    step[3] = bad
    with pytest.raises(sh.ShadowError, match=r"operator\[0\]\[3\] must be a finite number"):
        sh.compare_actions([action()], [step])


def test_compare_measures_the_shorter_length_and_never_authorizes():
    result = sh.compare_actions([action(), [3, 4, 0, 0, 0, 0, 0]], [[0, 0, 0, 0, 0, 0, 1]])
    assert result["compared_steps"] == 1
    assert result["authorized"] is False
    assert result["steps"][0]["gripper"] == 1.0
    assert result["summary"]["linear"] == {"mean": 0.0, "max": 0.0}


def test_compare_accepts_tuples_and_integers():
    result = sh.compare_actions([(3, 4, 0, 0, 0, 0, 0)], [(0, 0, 0, 0, 0, 0, 0)])
    assert result["steps"][0]["linear"] == 5.0


def test_append_log_writes_one_line_per_comparison_and_nothing_without_a_file(tmp_path):
    result = sh.compare_actions([action(1.0)], [action()])
    sh.append_log(sh.ShadowPolicy(True, ""), result)
    log = tmp_path / "shadow.log"
    sh.append_log(sh.ShadowPolicy(True, str(log)), result)
    sh.append_log(sh.ShadowPolicy(True, str(log)), result)
    lines = log.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 2
    assert json.loads(lines[0]) == {"summary": result["summary"], "compared_steps": 1}


def test_append_log_reports_a_log_that_cannot_be_opened(tmp_path):
    result = sh.compare_actions([action()], [action()])
    with pytest.raises(OSError):
        sh.append_log(sh.ShadowPolicy(True, str(tmp_path / "no_folder" / "shadow.log")), result)


# --- model weights -----------------------------------------------------------

def test_weights_probe_accepts_a_real_file_in_any_case_and_depth(tmp_path):
    deep = tmp_path / "a" / "b"
    deep.mkdir(parents=True)
    (deep / "MODEL.HEF").write_bytes(b"x")
    assert mw.contains_model_artifact(tmp_path)
    assert mw.contains_model_artifact(str(tmp_path), suffixes=[".HEF"])
    assert not mw.contains_model_artifact(tmp_path, suffixes=[".onnx"])


def test_weights_probe_ignores_empty_files_and_non_weights(tmp_path):
    (tmp_path / "empty.hef").write_bytes(b"")
    (tmp_path / ".gitkeep").write_bytes(b"x")
    (tmp_path / "tokenizer.json").write_bytes(b"x")
    assert not mw.contains_model_artifact(tmp_path)


def test_weights_probe_refuses_a_missing_directory_and_a_file(tmp_path):
    assert not mw.contains_model_artifact(tmp_path / "missing")
    plain = tmp_path / "file.hef"
    plain.write_bytes(b"x")
    assert not mw.contains_model_artifact(plain)


def test_weights_probe_stops_at_the_file_limit(tmp_path):
    for index in range(3):
        (tmp_path / f"a{index}.txt").write_bytes(b"x")
    (tmp_path / "z.hef").write_bytes(b"x")
    assert not mw.contains_model_artifact(tmp_path, max_files=3)
    assert mw.contains_model_artifact(tmp_path, max_files=4)


def test_weights_probe_does_not_follow_links(tmp_path):
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "m.hef").write_bytes(b"x")
    models = tmp_path / "models"
    models.mkdir()
    try:
        os.symlink(outside / "m.hef", models / "link.hef")
        os.symlink(outside, models / "folder", target_is_directory=True)
        os.symlink(outside, tmp_path / "linked_models", target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("symbolic links are not available here")
    assert not mw.contains_model_artifact(models)
    assert not mw.contains_model_artifact(tmp_path / "linked_models")


def test_weights_probe_counts_a_filesystem_error_as_absent(tmp_path, monkeypatch):
    (tmp_path / "m.hef").write_bytes(b"x")

    def boom(*_args, **_kwargs):
        raise PermissionError("denied")

    monkeypatch.setattr(mw.os, "walk", boom)
    assert not mw.contains_model_artifact(tmp_path)


# --- the HTTP routes ---------------------------------------------------------

def _call(url, body=None):
    data = body if isinstance(body, bytes) else json.dumps(body).encode("utf-8")
    request = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            return response.status, json.loads(response.read())
    except urllib.error.HTTPError as error:
        return error.code, json.loads(error.read())


def _serve(tmp_path, **options):
    server = VlaEngineServer(("127.0.0.1", 0), tmp_path, **options)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, thread, f"http://127.0.0.1:{server.server_address[1]}"


def _stop(server, thread):
    server.shutdown()
    server.server_close()
    thread.join(timeout=2)


def test_the_shadow_route_is_closed_until_it_is_switched_on(tmp_path):
    server, thread, base = _serve(tmp_path)
    try:
        assert _call(f"{base}/shadow/compare", {"proposed": [action()], "operator": [action()]})[0] == 404
    finally:
        _stop(server, thread)


def test_the_shadow_route_compares_refuses_and_reports_a_log_it_cannot_write(tmp_path):
    log = tmp_path / "shadow.log"
    server, thread, base = _serve(tmp_path, shadow=sh.ShadowPolicy(True, str(log)))
    try:
        status, body = _call(f"{base}/shadow/compare", {"proposed": [action(1.0)], "operator": [action()]})
        assert status == 200 and body["authorized"] is False
        assert len(log.read_text(encoding="utf-8").splitlines()) == 1
        status, body = _call(f"{base}/shadow/compare", {"proposed": [[0] * 6], "operator": [action()]})
        assert status == 400 and "7 numbers" in body["error"]
        status, _ = _call(f"{base}/shadow/compare", {"operator": [action()]})
        assert status == 400
    finally:
        _stop(server, thread)
    broken, thread, base = _serve(tmp_path, shadow=sh.ShadowPolicy(True, str(tmp_path / "no_folder" / "x.log")))
    try:
        status, body = _call(f"{base}/shadow/compare", {"proposed": [action()], "operator": [action()]})
        assert status == 500 and "cannot write the shadow log" in body["error"]
    finally:
        _stop(broken, thread)


def test_the_routes_refuse_hostile_bodies(tmp_path):
    server, thread, base = _serve(tmp_path)
    try:
        assert _call(f"{base}/trajectory/integrate", {"start": [0] * 6, "actions": "text"})[0] == 400
        assert _call(f"{base}/trajectory/integrate", {"start": [0] * 6, "actions": {"a": 1}})[0] == 400
        assert _call(f"{base}/trajectory/integrate", {"start": [0] * 6, "actions": [5]})[0] == 400
        assert _call(f"{base}/trajectory/integrate", {"actions": []})[0] == 400
        assert _call(f"{base}/trajectory/integrate", {"start": [0] * 6, "actions": [[0] * 7], "instruction_sha256": "ABC"})[0] == 400
        assert _call(f"{base}/tokens/decode", {"tokens": [1] * 7, "vocab_size": 1})[0] == 400
        assert _call(f"{base}/tokens/decode", {"tokens": "text"})[0] == 400
        assert _call(f"{base}/tokens/decode", {})[0] == 400
        assert _call(f"{base}/tokens/encode", {"action": [float("nan")] * 7})[0] == 400
        assert _call(f"{base}/tokens/encode", b"[1, 2]")[0] == 400
        assert _call(f"{base}/tokens/encode", b"{broken")[0] == 400
        assert _call(f"{base}/unknown", {})[0] == 404
        assert _call(f"{base}/confirmations/1/confirm", {})[0] == 404  # the confirmation section is off
    finally:
        _stop(server, thread)


def test_a_status_workspace_with_a_null_byte_is_not_inside_the_workspace(tmp_path):
    server, thread, base = _serve(tmp_path)
    try:
        for name in ("a%00b", "%00", "x%00/../.."):
            with pytest.raises(urllib.error.HTTPError) as caught:
                urllib.request.urlopen(f"{base}/status?workspace={name}", timeout=5)
            assert caught.value.code in (400, 403)
            caught.value.close()
    finally:
        _stop(server, thread)


def test_the_json_default_turns_dataclasses_and_enums_into_plain_values():
    @dataclasses.dataclass
    class Point:
        x: int

    class Color(enum.Enum):
        RED = "red"

    assert _json_default(Point(3)) == {"x": 3}
    assert _json_default(Color.RED) == "red"
    assert _json_default(object).startswith("<class")
