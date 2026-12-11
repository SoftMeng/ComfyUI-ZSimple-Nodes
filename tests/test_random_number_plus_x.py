"""Tests for RandomNumberPlusX.

Stubs comfy_api.latest so the node imports without ComfyUI/torch installed.
Covers:
  - Output schema: 6 outputs, names / types / order.
  - Input schema: seed only, native control enabled with step=10.
  - execute(): value of every output for two seeds.
  - execute(): accepts exactly one argument (seed).
"""

import inspect
import os
import sys
import types

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)


class _Schema:
    def __init__(self, *, node_id, display_name, category, search_aliases=None,
                 description=None, inputs=None, outputs=None):
        self.node_id = node_id
        self.display_name = display_name
        self.category = category
        self.search_aliases = search_aliases or []
        self.description = description
        self.inputs = inputs or []
        self.outputs = outputs or []


class _NodeOutput:
    def __init__(self, *args):
        self.result = args


class _ComfyNode:
    @classmethod
    def define_schema(cls):
        raise NotImplementedError


class _Input:
    def __init__(self, name, **kwargs):
        self.name = name
        self.display_name = kwargs.get("display_name")
        self.default = kwargs.get("default")
        self.control_after_generate = kwargs.get("control_after_generate")
        self.tooltip = kwargs.get("tooltip")
        self.options = kwargs.get("options", [])
        self.step = kwargs.get("step")


class _IntInput(_Input):
    def __init__(self, name, **kwargs):
        kwargs.setdefault("default", 0)
        super().__init__(name, **kwargs)


class _Output:
    def __init__(self, name="", display_name="", **kwargs):
        self.name = name
        self.display_name = display_name


class _IntOutput(_Output):
    pass


class _StringOutput(_Output):
    pass


class _IO:
    Schema = _Schema
    NodeOutput = _NodeOutput
    ComfyNode = _ComfyNode
    Int = type("Int", (), {"Input": _IntInput, "Output": _IntOutput})
    String = type("String", (), {"Input": _Input, "Output": _StringOutput})


def _install_io_stubs():
    comfy_api = types.ModuleType("comfy_api")
    latest = types.ModuleType("comfy_api.latest")
    latest.io = _IO
    comfy_api.latest = latest
    sys.modules["comfy_api"] = comfy_api
    sys.modules["comfy_api.latest"] = latest


_install_io_stubs()

from nodes.random_number_plus_x import RandomNumberPlusX


def test_schema_outputs():
    outputs = RandomNumberPlusX.define_schema().outputs
    assert [o.name for o in outputs] == [
        "int_out",
        "string_out",
        "number_out",
        "next_int",
        "next_string_out",
        "next_number_out",
    ]
    assert isinstance(outputs[0], _IntOutput)
    assert isinstance(outputs[1], _StringOutput)
    assert isinstance(outputs[2], _IntOutput)
    assert isinstance(outputs[3], _IntOutput)
    assert isinstance(outputs[4], _StringOutput)
    assert isinstance(outputs[5], _IntOutput)


def test_schema_inputs():
    inputs = RandomNumberPlusX.define_schema().inputs
    # 只有 seed 一个输入；生成后控制完全交给 ComfyUI 原生控件
    assert [i.name for i in inputs] == ["seed"]

    seed = inputs[0]
    assert isinstance(seed, _IntInput)
    assert seed.default == 0
    # 原生「生成后控制」必须开启（由 step 决定步长）
    assert seed.control_after_generate is True
    # 递增/递减/随机的步长 = 输入规格里声明的 step
    assert seed.step == 10


def test_execute_outputs():
    out = RandomNumberPlusX.execute(0)
    assert out.result == (0, "0", 0, 1, "1", 1)

    out = RandomNumberPlusX.execute(41)
    assert out.result == (41, "41", 41, 42, "42", 42)


def test_execute_single_argument():
    params = list(inspect.signature(RandomNumberPlusX.execute).parameters)
    assert params == ["seed"]


if __name__ == "__main__":
    # Standalone runner — pytest can't import from this layout because root
    # __init__.py pulls in folder_paths which isn't installed in dev envs.
    import traceback

    tests = [(name, fn) for name, fn in globals().items()
             if name.startswith("test_") and callable(fn)]
    passed = 0
    failed = 0
    for name, fn in tests:
        try:
            fn()
            print(f"PASS  {name}")
            passed += 1
        except Exception:
            traceback.print_exc()
            print(f"FAIL  {name}")
            failed += 1
    print(f"\n{passed} passed, {failed} failed, {passed + failed} total")
    sys.exit(0 if failed == 0 else 1)
