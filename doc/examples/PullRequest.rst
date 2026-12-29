PullRequest
===========

Create a new Pull Request
-------------------------

.. code-block:: python

    >>> repo = g.get_repo("PyGithub/PyGithub")
    >>> body = '''
    >>> SUMMARY
    >>> Change HTTP library used to send requests
    >>>
    >>> TESTS
    >>>   - [x] Send 'GET' request
    >>>   - [x] Send 'POST' request with/without body
    >>> '''
    >>> pr = repo.create_pull(base="master", head="develop", title="Use 'requests' instead of 'httplib'", body=body)
    >>> pr
    PullRequest(title="Use 'requests' instead of 'httplib'", number=664)

Get Pull Request by Number
---------------------------

.. code-block:: python

    >>> repo = g.get_repo("PyGithub/PyGithub")
    >>> pr = repo.get_pull(664)
    >>> pr
    PullRequest(title="Use 'requests' instead of 'httplib'", number=664)

Get Pull Requests by Query
--------------------------

.. code-block:: python

    >>> repo = g.get_repo("PyGithub/PyGithub")
    >>> pulls = repo.get_pulls(state='open', sort='created', base='master')
    >>> for pr in pulls:
    ...    print(pr.number)
    ...
    400
    861
    875
    876

Add and modify Pull Request comment
-----------------------------------

.. code-block:: python

    >>> repo = g.get_repo("PyGithub/PyGithub")
    >>> pr = repo.get_pull(2390)
    >>> last_commit = pr.get_commits()[pr.commits - 1]
    >>> comment = pr.create_comment("This is a comment", last_commit, "file.txt", 0)
    >>> comment
    PullRequestComment(user=NamedUser(login="anonymous"), id=1057297855)
    >>> comment.body
    'This is a comment'
    >>> comment.edit("This is a modified comment")
    >>> comment.body
    'This is a modified comment'

Get the files changed in a Pull Request
---------------------------------------

.. code-block:: python

    >>> repo = g.get_repo("PyGithub/PyGithub")
    >>> pr = repo.get_pull(664)
    >>> for file in pr.get_files():
    ...     print(file.filename, file.status, file.additions, file.deletions)
    ...
    github/Requester.py modified 12 4
    tests/Requester.py added 30 0

Each ``File`` also has a ``patch`` attribute containing the unified diff for that file.

Create a review with inline comments
------------------------------------

Inline comments use ``line`` (the line number in the file) and ``side`` (``"RIGHT"`` for the new version, ``"LEFT"`` for the old one).
The line must be part of the diff, otherwise GitHub rejects the whole review.

.. code-block:: python

    >>> repo = g.get_repo("PyGithub/PyGithub")
    >>> pr = repo.get_pull(664)
    >>> comments = [
    ...     {"path": "github/Requester.py", "line": 42, "side": "RIGHT", "body": "Should this handle a timeout?"},
    ...     {"path": "tests/Requester.py", "line": 10, "side": "RIGHT", "body": "Nice test case."},
    ... ]
    >>> review = pr.create_review(body="Looks good, a couple of questions.", event="COMMENT", comments=comments)
    >>> review
    PullRequestReview(id=1234567890, user=NamedUser(login="anonymous"))

``event`` can be ``"APPROVE"``, ``"REQUEST_CHANGES"`` or ``"COMMENT"``. Leave it out to create a pending review that can be submitted later.
