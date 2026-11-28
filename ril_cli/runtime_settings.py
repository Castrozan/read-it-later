import os


def repository_name() -> str:
    return os.environ.get("RIL_REPOSITORY_NAME", "read-it-later")
