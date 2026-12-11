"""Seed generator with a native control-after-generate step of 10."""
from comfy_api.latest import io


class RandomNumberPlusX(io.ComfyNode):

    @classmethod
    def define_schema(cls):
        return io.Schema(
            node_id="RandomNumberPlusX",
            display_name="Random Number Plus X",
            category="ZSimple-Nodes",
            search_aliases=["random", "seed", "rng", "step10"],
            description="在 ComfyUI 原生「生成后控制」上把步长设为 10：递增 +10 / 递减 −10 / 随机落在 10 的倍数。控件徽标文案固定显示 +1/-1，实际步长以 seed 输入框 tooltip 为准。",
            inputs=[
                io.Int.Input(
                    "seed",
                    default=0,
                    min=0,
                    max=0xFFFFFFFFFFFFFFFF,
                    step=10,
                    control_after_generate=True,
                    tooltip="生成后控制的步长 = 本输入的 step：递增 +10 / 递减 −10 / 随机落在 10 的倍数（控件徽标文案固定显示 +1/-1，实际步长以本提示为准）",
                ),
            ],
            outputs=[
                io.Int.Output("int_out"),
                io.String.Output("string_out"),
                io.Int.Output("number_out"),
                io.Int.Output("next_int"),
                io.String.Output("next_string_out"),
                io.Int.Output("next_number_out"),
            ],
        )

    @classmethod
    def execute(cls, seed: int) -> io.NodeOutput:
        next_seed = seed + 1
        return io.NodeOutput(int(seed), str(seed), seed, next_seed, str(next_seed), next_seed)
