Release
=======

Get list of releases
--------------------

.. code-block:: python

    >>> repo = g.get_repo("PyGithub/PyGithub")
    >>> for release in repo.get_releases()[:3]:
    ...    print(release.tag_name)
    ...
    v3.0.0b2
    v2.11.0
    v2.10.0

Get the latest release
----------------------

.. code-block:: python

    >>> repo = g.get_repo("PyGithub/PyGithub")
    >>> release = repo.get_latest_release()
    >>> release.name
    'v2.11.0'

Note that drafts and prereleases are never returned as the latest release.

Get a release by tag name
-------------------------

.. code-block:: python

    >>> repo = g.get_repo("PyGithub/PyGithub")
    >>> repo.get_release("v2.11.0")
    GitRelease(name="v2.11.0")

Create a release
----------------

.. code-block:: python

    >>> repo = g.get_repo("PyGithub/PyGithub")
    >>> repo.create_git_release(tag="v1.0.0", name="Version 1.0.0", message="First stable release")
    GitRelease(name="Version 1.0.0")

If the tag does not exist yet, it is created from the default branch.
Use ``target_commitish`` to create it from another branch or commit.

Create a draft release with generated release notes
---------------------------------------------------

.. code-block:: python

    >>> repo = g.get_repo("PyGithub/PyGithub")
    >>> release = repo.create_git_release(tag="v1.1.0", draft=True, generate_release_notes=True)
    >>> release.draft
    True

Upload a file to a release
--------------------------

.. code-block:: python

    >>> repo = g.get_repo("PyGithub/PyGithub")
    >>> release = repo.get_release("v1.0.0")
    >>> asset = release.upload_asset("dist/package.zip")
    >>> asset.name
    'package.zip'
