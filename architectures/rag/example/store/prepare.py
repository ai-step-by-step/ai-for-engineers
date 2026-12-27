"""Gets a notebook ready: checks Python and the models, and makes a copy to work on."""
import pathlib
import shutil
import tempfile

import rag
import ready  # in shared/


def check():
    ready.check(search=True)


def copy():
    """Copy the documents to a temporary folder, with an empty index, so you can break things."""
    work = pathlib.Path(tempfile.mkdtemp())
    shutil.copytree(rag.HERE / "documents", work / "documents")
    rag.LOGS = work
    return work / "documents", rag.open_index(work / "index.db")
