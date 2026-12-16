Utilities
=========

Authentication
--------------

.. autoclass:: github.Auth.Login
.. autoclass:: github.Auth.Token
.. autoclass:: github.Auth.JWT
.. autoclass:: github.Auth.AppAuth
.. autoclass:: github.Auth.AppAuthToken
.. autoclass:: github.Auth.AppInstallationAuth
.. autoclass:: github.Auth.AppUserAuth
.. autoclass:: github.Auth.NetrcAuth

Logging
-------

PyGithub uses the ``github`` logger and inherits the application's logging configuration.
It does not write to the console by default. To enable console output for troubleshooting,
call ``github.enable_console_debug_logging()``.

.. autofunction:: github.enable_console_debug_logging

Error Handling
--------------

.. automodule:: github.GithubException

GitHub can return HTTP 202 while it computes a result, such as repository statistics.
By default, PyGithub polls GET and HEAD requests until GitHub returns a different
status. If no wait time is set, each retry uses the current value of
``github.Consts.PROCESSING_202_WAIT_TIME``, which defaults to two seconds.
Setting the wait time to zero allows an immediate retry. The usual request
interval still applies to the next independent request.

Set ``processing_202_wait_time`` (seconds) and ``processing_202_max_retries`` on
``Github`` or ``GithubIntegration`` to change this behavior. For example,
``Github(processing_202_max_retries=3)`` makes at most three retries after the
initial request. If the last response is still 202, PyGithub raises
:class:`github.GithubException.GithubException` with that status and the response
headers. Set the limit to ``0`` to skip retries or ``None`` for unlimited retries.

Rate limits
-----------

GitHub limits the number of API requests per authentication. Limits are counted separately for different resources,
like ``core``, ``search``, or ``graphql``. PyGithub provides these limits as a
:class:`github.RateLimitOverview.RateLimitOverview`, where ``resources`` has one :class:`github.Rate.Rate` per resource.

Classes :class:`github.MainClass.Github`, :class:`github.GithubIntegration.GithubIntegration`, and all :class:`github.GithubObject.GithubObject` instances provide :attr:`github.GithubObject.GithubObject.current_rate_limits`:
    This returns the latest rate limits known and sends no request. These are collected from each API response. Resources for which rate limits are not known yet are ``None``.  Call ``update()`` to fetch the latest rate limits.

For example, pause before running out of requests, after a fetched page has been fully consumed. Searching code counts
against the ``code_search`` resource, not ``core`` like most other requests. The page tells which resource its
pagination requests count against, and ``current_rate_limits`` provides the latest rate limit of that resource.
There is no need to wait after the last page, and a response might not report any rate limit::

    import time

    results = gh.search_code("query")
    for page in results.pages():
        # process the current page
        for result in page:
            print(result.path)

        # before fetching the next page, inspect the rate limit for page requests
        if results.has_unfetched_pages and page.rate_limit is not None:
            # the rate limit known when the page was fetched
            rate = page.rate_limit

            # alternatively, the most recent rate limit of the same resource type
            rate = gh.current_rate_limits.get_rate_limit(page.rate_limit.resource)

            # if we run low on remaining requests
            if rate.remaining < 10:
                # defer fetching next page until after reset
                time.sleep(rate.resets_in_seconds)

Get values for a resource that has not been used yet::

    rate_limits = repo.current_rate_limits
    if rate_limits.resources.search is None:
        rate_limits = rate_limits.update()
    print(rate_limits.resources.search.remaining)

All PyGithub objects (:class:`github.GithubObject.GithubObject`) provide the rate limit reported when the instance was retrieved as a :class:`github.Rate.Rate` via
:attr:`github.GithubObject.GithubObject.rate_limit`, which is ``None`` if that response did not report any. This value
does not change with later requests, and it is ``None`` for lazy objects that have not been fetched yet.
This does not send any request.

Likewise, each page returned by :meth:`github.PaginatedList.PaginatedList.pages` and
``PaginatedList.get_page()`` provides the rate limit reported by the response of that page via
:attr:`github.PaginatedList.Page.rate_limit`.

Rate limits are counted per authentication and server, so objects retrieved with a different authentication,
for example through an installation of a GitHub App, provide their own rate limits.

Default argument
----------------

:const:`github.NotSet` is a special value for arguments you don't want to provide. You should not have to manipulate it directly, because it's the default value of all parameters accepting it. Just note that it is different from :const:`None`, which is an allowed value for some parameters.

Refreshing objects
------------------

Objects cache the attributes they receive from GitHub. Reading an attribute again
does not fetch a fresh value if it has already been loaded. Use
:meth:`github.GithubObject.CompletableGithubObject.update` to refresh an existing
object in place, for example when checking a pull request's mergeability after
GitHub has had time to calculate it:

.. code-block:: python

    pull = repo.get_pull(42)
    print(pull.mergeable)

    # Later, refresh the same object before checking its current state.
    pull.update()
    print(pull.mergeable)

``update()`` makes a conditional request using the object's cached ETag and
Last-Modified headers, when available. It returns ``False`` if GitHub responds
with ``304 Not Modified``; otherwise, it refreshes the attributes and returns
``True``. This return value describes the refresh, not whether the pull request
is mergeable. Request errors raise the usual :class:`github.GithubException.GithubException`.

.. automethod:: github.GithubObject.CompletableGithubObject.update

Pagination
----------

.. autoclass:: github.PaginatedList.PaginatedList()
   :inherited-members:

.. autoclass:: github.PaginatedList.Page()

.. _utilities-classes-with-paginated-properties:

Classes with paginated properties
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

The GitHub API has the "feature" of paginated properties.
Some objects returned by the API have a property that allows for pagination.
Fetching subsequent pages of that property means fetching the entire object (with all other properties)
and the specified page of the paginated property. Iterating over the paginated property means fetching
all other properties multiple times. Fortunately, the allowed size of each page (``per_page`` is usually 300,
in contrast to the "usual" ``per_page`` maximum of 100).

A few classes have paginated properties. The classes and their paginated properties are:

- :meth:`github.Commit.Commit.files`
- :meth:`github.Comparison.Comparison.commits`
- :meth:`github.EnterpriseConsumedLicenses.EnterpriseConsumedLicenses.users`

Iterating those properties may fetch multiple pages of items. The size of these pages is controlled by the ``per_page`` setting:

Objects created directly
""""""""""""""""""""""""

Objects created via the following methods fetch the first page of items, together with the object itself. Each method
provides a ``…_per_page`` parameter. The first page and all subsequent pages have this size.

- :meth:`github.Repository.Repository.compare` with parameter ``comparison_commits_per_page``
- :meth:`github.Repository.Repository.get_commit` with parameter ``commit_files_per_page``
- :meth:`github.Enterprise.Enterprise.get_consumed_licenses` with parameter ``licence_users_per_page``

Objects created indirectly
""""""""""""""""""""""""""

Objects returned by other methods fetches pages with page size as configured via ``Github(per_page=…)`` (unless ``Github(per_page=30)``).

The classes also provide a ``get`` method to fetches the paginated property with a given page size:

- :meth:`github.Commit.Commit.get_files` with parameter ``commit_files_per_page``
- :meth:`github.Comparison.Comparison.get_commits` with parameter ``comparison_commits_per_page``
- :meth:`github.EnterpriseConsumedLicenses.EnterpriseConsumedLicenses.get_users` with parameter ``licence_users_per_page``

PyGithub per_page setting
"""""""""""""""""""""""""

If none of the above ``…_per_page`` parameters is set, the value given via ``Github(per_page=…)`` is used instead (unless ``Github(per_page=30)``).
If no value for ``Github(per_page=…)`` is given, the GitHub API defines a default page size for each paginated property.

Example:

.. code-block:: python

    sha = "c4ec16a18bb4401e89967a8e395103c95cca5c2f"
    repo_name = "PyGithub/PyGithub"

    # page size for paginated lists returned by get_… methods
    g = github.Github(per_page=100)
    repo = g.get_repo(repo_name)

    # page size for the Commit.files property only
    commit = repo.get_commit(sha, commit_files_per_page=300)

    # files are fetched in pages of 300, not 100,
    # where the first page has already been retrieved via repo.get_commit
    for file in commit.files:
        pass

Alternatively, a ``get_*`` method exists for each paginated property, which allows to provide a
``per_page`` argument. This method is usually useful if the object is retrieved indirectly.

Example:

.. code-block:: python

    sha1 = "18eeb269686aa5ee61ee7305ffbc3f0146c0bf5c"
    sha2 = "c4ec16a18bb4401e89967a8e395103c95cca5c2f"
    repo_name = "PyGithub/PyGithub"

    # page size for paginated lists returned by methods
    g = github.Github(per_page=100)
    repo = g.get_repo(repo_name)

    # page size for the Compare.commits property only
    compare = repo.compare(sha1, sha2, comparison_commits_per_page=1)

    # iterating over Compare.commits happens in pages of 1
    commit = compare.commits[0]

    # here, files are fetched with configured page size of 100
    for file in commit.files:
        pass

    # here, files are fetched in pages of 300
    for file in commit.get_files(per_page=300):
        pass

Input classes
-------------

.. autoclass:: github.InputFileContent.InputFileContent
.. autoclass:: github.InputGitAuthor.InputGitAuthor
.. autoclass:: github.InputGitTreeElement.InputGitTreeElement

Raw Requests
------------

If you need to make requests to APIs not yet supported by PyGithub,
you can use the :class:`.Requester` object directly, available as :attr:`object.requester` on most PyGithub objects.

.. autoclass:: github.Requester.Requester
    :members:
