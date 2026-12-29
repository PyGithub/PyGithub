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

You can also use ``file.patch`` to get the diff for each file.

Create a review with inline comments
------------------------------------

To comment on a specific line, set ``line`` to the line number and ``side`` to ``"RIGHT"`` (new code) or ``"LEFT"`` (old code). The line has to be part of the diff or GitHub will reject the review.

.. code-block:: python

    >>> repo = g.get_repo("PyGithub/PyGithub")
    >>> pr = repo.get_pull(664)
    >>> comments = [
    ...     {"path": "github/Requester.py", "line": 42, "side": "RIGHT", "body": "Could we add a retry here?"},
    ...     {"path": "tests/Requester.py", "line": 10, "side": "RIGHT", "body": "Good coverage on this."},
    ... ]
    >>> review = pr.create_review(body="Overall looks good, left a few comments.", event="COMMENT", comments=comments)
    >>> review
    PullRequestReview(id=1234567890, user=NamedUser(login="anonymous"))

Set ``event`` to ``"APPROVE"``, ``"REQUEST_CHANGES"`` or ``"COMMENT"``. If you leave it out, the review stays pending until you submit it.
