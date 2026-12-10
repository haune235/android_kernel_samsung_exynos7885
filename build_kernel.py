from kernelbuild_common import KernelBuild, logging
from kernelbuild_common.compiler import CompilerClang
from argparse import ArgumentParser
from pathlib import Path


class EurekaKernelBuild(KernelBuild):
    def __init__(self):
        super().__init__(
            "Eureka", arch="arm64", kernelType="Image", anykernelDir=Path("AnyKernel3")
        )

    def initArgParser(self) -> ArgumentParser:
        parser = super().initArgParser()
        parser.add_argument(
            "--target", type=str, required=True, help="Target device (a10/a20/...)"
        )
        parser.add_argument(
            "--no-ksu",
            action="store_true",
            help="Don't include BakaSU support in kernel",
        )
        parser.add_argument(
            "--gsi",
            action="store_true",
            help="Include GSI/Treble compatibility options",
        )
        return parser

    def verifyArgs(self):
        supplist = ["a10", "a20", "a20e", "a30", "a30s", "a40", "m20", "jackpotlte"]
        if not self.args.target in supplist:
            logging.error(
                f"Invalid target '{self.args.target}'. Supported: {', '.join(supplist)}"
            )
            return False
        return True

    def buildDefconfigList(self) -> "list[str]":
        args = self.args
        defconfigs = ["exynos7885_defconfig", f"{args.target}.config"]
        if args.no_ksu:
            defconfigs.append("noksu.config")
        else:
            defconfigs.append("bakasu.config")
        if args.gsi:
            defconfigs.append("gsi.config")
        return defconfigs

    def additionalMakeArgs(self) -> "list[str]":
        return CompilerClang.ADDITIONALARGS_LLVM_FULL

    def preBuildInfo(self) -> "dict[str, str]":
        args = self.args
        return {
            "TARGET_DEVICE": args.target,
            "TARGET_INCLUDES_BAKASU": not args.no_ksu,
            "TARGET_INCLUDES_GSI": args.gsi,
        }

    def zipName(self, name: str, time: str):
        suffix = "GSI" if self.args.gsi else "stock"
        root_suffix = "BakaSU" if not self.args.no_ksu else "no-BakaSU"
        return f"{name}_{self.args.target}_{suffix}_{root_suffix}_{time}.zip"

    def anykernelFiles(self) -> "list[str]":
        return ["version"]


def main():
    b = EurekaKernelBuild()
    b.build()


if __name__ == "__main__":
    main()
