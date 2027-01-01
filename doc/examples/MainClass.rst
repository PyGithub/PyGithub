Main Class
==========

This is the main class.

Get current user
----------------

.. code-block:: python

    >>> user = g.get_user()
    >>> user.login
    u'sfdye'

Get user by name
----------------

.. code-block:: python

    >>> user = g.get_user("sfdye")
    >>> user.name
    u'Wan Liuyang'

Get repository by name
----------------------

.. code-block:: python

    >>> repo = g.get_repo("PyGithub/PyGithub")
    >>> repo.name
    u'PyGithub'

Get organization by name
------------------------

.. code-block:: python

    >>> org = g.get_organization("PyGithub")
    >>> org.login
    u'PyGithub'

List runner groups available to a repository
--------------------------------------------

Use the repository name without the owner. The group list and its membership
lists are paginated. GitHub-hosted runners and self-hosted runners have
different attributes.

.. code-block:: python

    >>> org = g.get_organization("sample")
    >>> for group in org.get_self_hosted_runner_groups(visible_to_repository="app"):
    ...     print(group.id, group.name, group.visibility)
    ...     for runner in group.get_runners():
    ...         print(runner.name, runner.busy)
    ...     for hosted in group.get_hosted_runners():
    ...         print(hosted.name, hosted.platform)

Manage an organization's runner group
--------------------------------------

These operations change the organization's runner configuration and require
write access. Use repository IDs and runner IDs for membership changes.

.. code-block:: python

    >>> app = org.get_repo("app")
    >>> group = org.create_self_hosted_runner_group(
    ...     "builders",
    ...     visibility="selected",
    ...     selected_repository_ids=[app.id],
    ...     allows_public_repositories=False,
    ... )
    >>> group.add_runner(25)
    >>> for repository in group.get_repositories():
    ...     print(repository.full_name)
    >>> group.edit(
    ...     name=group.name,
    ...     restricted_to_workflows=True,
    ...     selected_workflows=["sample/app/.github/workflows/build.yml@refs/heads/main"],
    ... )

Use ``add_repository`` and ``remove_repository`` to change access for one
repository. ``set_repositories`` replaces the entire selection. Likewise,
``set_runners`` replaces all self-hosted runner assignments in the group.
Passing an empty list to either replacement method clears that selection.

Get enterprise consumed licenses by name
----------------------------------------

.. code-block:: python

    >>> enterprise = g.get_enterprise_consumed_licenses("PyGithub")
    >>> enterprise_consumed_licenses = enterprise.get_enterprise_consumed_licenses()
    >>> enterprise_consumed_licenses.total_seats_consumed
    5000

Search repositories by language
-------------------------------

.. code-block:: python

    >>> repositories = g.search_repositories(query='language:python')
    >>> for repo in repositories:
    ...    print(repo)
    ...
    Repository(full_name="vinta/awesome-python")
    Repository(full_name="donnemartin/system-design-primer")
    Repository(full_name="toddmotto/public-apis")
    Repository(full_name="rg3/youtube-dl")
    Repository(full_name="tensorflow/models")
    Repository(full_name="django/django")

Search repositories based on number of issues with good-first-issue
-------------------------------------------------------------------

.. code-block:: python

    >>> repositories = g.search_repositories(query='good-first-issues:>3')
    >>> for repo in repositories:
    ...    print(repo)
    ...
    Repository(full_name="vuejs/vue")
    Repository(full_name="facebook/react")
    Repository(full_name="facebook/react-native")
    Repository(full_name="electron/electron")
    Repository(full_name="Microsoft/vscode")
