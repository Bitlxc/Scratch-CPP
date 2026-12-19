from tests import scratch_template140_test as case
from tests.verify_template_objects import run, verify as verify_objects


def verify():
    verify_objects(case, 140)


if __name__ == "__main__":
    run(case, 140)
