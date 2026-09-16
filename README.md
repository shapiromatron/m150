# M-150

A python CLI wrapping [caffeinate](https://www.youtube.com/watch?v=c6TB6ifUSLg) on macOS.

## Install

Install [uv](https://docs.astral.sh/uv/).

```sh
# run for 0.001 hours (~5 seconds)
uv run m150.py --duration 0.001
```

Or, create an alias:

```bash
alias awake="uv run /path/to/m150.py"
awake --help
awake -d 0.001
awake -d 0.001 -q
```
