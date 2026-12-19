"""Build scripts stay at the root; acceptance suites run as package modules."""
import sys

def command(script):
    args = [sys.executable, '-X', 'utf8']
    if script == 'build_scratch_vm.py':
        return [*args, script]
    return [*args, '-m', 'tests.' + script.removesuffix('.py')]
