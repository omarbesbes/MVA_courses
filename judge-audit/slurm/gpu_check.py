"""Can this node's GPU run a program? Some Ruche GPU nodes refuse every program while
nvidia-smi shows the card idle (docs/RUCHE_FOR_AGENTS.md, section 7). Tries for about a minute;
exit code 0 if a computation succeeded on the card, 1 otherwise."""

import sys
import time


def main() -> int:
    try:
        import torch
    except Exception as exc:  # a broken environment is not a bad node: fail loudly, differently
        print(f"gpu_check: cannot import torch ({exc!r})")
        return 2
    last = None
    for attempt in range(6):
        try:
            if not torch.cuda.is_available():
                raise RuntimeError("torch.cuda.is_available() is False")
            x = torch.arange(1024, device="cuda", dtype=torch.float32)
            value = float((x @ x).item())
            props = torch.cuda.get_device_properties(0)
            print(f"gpu_check: ok ({props.name}, {props.total_memory / 2**30:.1f} GiB, torch {torch.__version__}, check value {value:.0f})")
            return 0
        except Exception as exc:
            last = exc
            print(f"gpu_check: attempt {attempt + 1}/6 failed: {type(exc).__name__}: {exc}")
            time.sleep(12)
    print(f"gpu_check: the GPU is unusable ({last!r})")
    return 1


if __name__ == "__main__":
    sys.exit(main())
