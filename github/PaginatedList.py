############################ Copyrights and license ############################
#                                                                              #
# Copyright 2012 Vincent Jacques <vincent@vincent-jacques.net>                 #
# Copyright 2012 Zearin <zearin@gonk.net>                                      #
# Copyright 2013 AKFish <akfish@gmail.com>                                     #
# Copyright 2013 Bill Mill <bill.mill@gmail.com>                               #
# Copyright 2013 Vincent Jacques <vincent@vincent-jacques.net>                 #
# Copyright 2013 davidbrai <davidbrai@gmail.com>                               #
# Copyright 2014 Thialfihar <thi@thialfihar.org>                               #
# Copyright 2014 Vincent Jacques <vincent@vincent-jacques.net>                 #
# Copyright 2015 Dan Vanderkam <danvdk@gmail.com>                              #
# Copyright 2015 Eliot Walker <eliot@lyft.com>                                 #
# Copyright 2016 Peter Buckley <dx-pbuckley@users.noreply.github.com>          #
# Copyright 2017 Jannis Gebauer <ja.geb@me.com>                                #
# Copyright 2018 Gilad Shefer <gshefer@redhat.com>                             #
# Copyright 2018 Joel Koglin <JoelKoglin@gmail.com>                            #
# Copyright 2018 Steve Kowalik <steven@wedontsleep.org>                        #
# Copyright 2018 Wan Liuyang <tsfdye@gmail.com>                                #
# Copyright 2018 netsgnut <284779+netsgnut@users.noreply.github.com>           #
# Copyright 2018 sfdye <tsfdye@gmail.com>                                      #
# Copyright 2019 Steve Kowalik <steven@wedontsleep.org>                        #
# Copyright 2019 Wan Liuyang <tsfdye@gmail.com>                                #
# Copyright 2020 Emir Hodzic <emir.hodzich@gmail.com>                          #
# Copyright 2020 Steve Kowalik <steven@wedontsleep.org>                        #
# Copyright 2021 Mark Walker <mark.walker@realbuzz.com>                        #
# Copyright 2021 Steve Kowalik <steven@wedontsleep.org>                        #
# Copyright 2023 Andrew Dawes <53574062+AndrewJDawes@users.noreply.github.com> #
# Copyright 2023 Enrico Minack <github@enrico.minack.dev>                      #
# Copyright 2023 Jirka Borovec <6035284+Borda@users.noreply.github.com>        #
# Copyright 2023 Trim21 <trim21.me@gmail.com>                                  #
# Copyright 2023 YugoHino <henom06@gmail.com>                                  #
# Copyright 2024 Enrico Minack <github@enrico.minack.dev>                      #
# Copyright 2025 Enrico Minack <github@enrico.minack.dev>                      #
# Copyright 2025 Hugo van Kemenade <1324225+hugovk@users.noreply.github.com>   #
# Copyright 2025 Matej Focko <mfocko@users.noreply.github.com>                 #
# Copyright 2025 Sam <35731946+sam93210@users.noreply.github.com>              #
# Copyright 2025 odedperezcodes <oded.perez.codes@gmail.com>                   #
# Copyright 2026 Enrico Minack <github@enrico.minack.dev>                      #
# Copyright 2026 Mikhail f. Shiryaev <mr.felixoid@gmail.com>                   #
# Copyright 2026 Noethix <ryuga.rago1111@gmail.com>                            #
#                                                                              #
# This file is part of PyGithub.                                               #
# http://pygithub.readthedocs.io/                                              #
#                                                                              #
# PyGithub is free software: you can redistribute it and/or modify it under    #
# the terms of the GNU Lesser General Public License as published by the Free  #
# Software Foundation, either version 3 of the License, or (at your option)    #
# any later version.                                                           #
#                                                                              #
# PyGithub is distributed in the hope that it will be useful, but WITHOUT ANY  #
# WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS    #
# FOR A PARTICULAR PURPOSE. See the GNU Lesser General Public License for more #
# details.                                                                     #
#                                                                              #
# You should have received a copy of the GNU Lesser General Public License     #
# along with PyGithub. If not, see <http://www.gnu.org/licenses/>.             #
#                                                                              #
################################################################################

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator
from typing import Any, Generic, TypeVar, overload

from github import Consts
from github.GithubObject import GithubObject, rate_limit_from_headers
from github.Rate import Rate
from github.Requester import Requester

T = TypeVar("T", bound=GithubObject)


class Page(list[T]):
    """
    A single page of a :class:`PaginatedList`, as returned by :meth:`PaginatedList.pages` and
    :meth:`PaginatedList.get_page`.

    Provides the elements of that page like a list.

    """

    def __init__(self, elements: Iterable[T], requester: Requester, headers: dict[str, str | int] | None):
        super().__init__(elements)
        self.__requester = requester
        self.__headers = headers or {}

    @property
    def rate_limit(self) -> Rate | None:
        """
        Rate limit reported by the response that provided this page, ``None`` if that response did not report any.

        This does not send any request and does not get updated by later requests.

        """
        attributes = rate_limit_from_headers(self.__headers)
        if not attributes:
            return None
        return Rate(self.__requester, self.__headers, attributes)

    def copy(self) -> Page[T]:
        """
        Creates a shallow copy of this page.
        """
        return Page(self, self.__requester, self.__headers)

    def _reversed(self) -> Page[T]:
        return Page(self[::-1], self.__requester, self.__headers)


class PaginatedListBase(Generic[T]):
    __elements: list[T]
    __pages: list[Page[T]]

    def _couldGrow(self) -> bool:
        raise NotImplementedError

    def _fetchNextPage(self) -> Page[T]:
        raise NotImplementedError

    def __init__(self, first_page: Page[T] | None = None) -> None:
        self.__elements = [] if first_page is None else list(first_page)
        self.__pages = [] if first_page is None else [first_page]

    @overload
    def __getitem__(self, index: int) -> T: ...

    @overload
    def __getitem__(self, index: slice) -> _Slice: ...

    def __getitem__(self, index: int | slice) -> T | _Slice:
        assert isinstance(index, (int, slice))
        if isinstance(index, int):
            self.__fetchToIndex(index)
            return self.__elements[index]
        else:
            return self._Slice(self, index)

    def __iter__(self) -> Iterator[T]:
        yield from self.__elements
        while self._couldGrow():
            newElements = self._grow()
            yield from newElements

    @property
    def has_unfetched_pages(self) -> bool:
        """
        Whether this list has pages that have not been fetched yet, so that continuing to iterate sends a request.

        This does not send any request. An empty or not yet fetched list may report ``True`` until the first response.

        """
        return self._couldGrow()

    def pages(self) -> Iterator[Page[T]]:
        """
        Iterates over the individual pages of this list, fetching them only when needed.

        Pages that have been fetched already, also through iterating or indexing this list, are not fetched again.
        In a reversed list, pages come last to first, and the elements of each page are reversed as well.
        Every response provides a page, so an empty list has a single empty page.

        """
        index = 0
        while index < len(self.__pages) or self._couldGrow():
            if index == len(self.__pages):
                self._grow()
            else:
                # pages are mutable, a copy makes sure modifying a yielded page does not affect later calls to pages()
                yield self.__pages[index].copy()
                index += 1

    def _isBiggerThan(self, index: int) -> bool:
        return len(self.__elements) > index or self._couldGrow()

    def __fetchToIndex(self, index: int) -> None:
        while len(self.__elements) <= index and self._couldGrow():
            self._grow()

    def _grow(self) -> Page[T]:
        newPage = self._fetchNextPage()
        self.__elements += newPage
        self.__pages.append(newPage)
        return newPage

    @property
    def _fetched_count(self) -> int:
        return len(self.__elements)

    def _clear(self) -> None:
        self.__elements.clear()
        self.__pages.clear()

    def _reverse(self) -> None:
        self.__elements.reverse()
        self.__pages = [page._reversed() for page in self.__pages[::-1]]

    class _Slice:
        def __init__(self, theList: PaginatedListBase[T], theSlice: slice):
            if theSlice.step == 0:
                raise ValueError("slice step cannot be zero")
            self.__list = theList
            self.__start = theSlice.start or 0
            self.__stop = theSlice.stop
            self.__step = theSlice.step or 1

        def __iter__(self) -> Iterator[T]:
            index = self.__start
            while not self.__finished(index):
                if self.__list._isBiggerThan(index):
                    yield self.__list[index]  # type: ignore
                    index += self.__step
                else:
                    return

        def __finished(self, index: int) -> bool:
            return self.__stop is not None and index >= self.__stop


class PaginatedList(PaginatedListBase[T]):
    """
    This class abstracts the `pagination of the REST API <https://docs.github.com/en/rest/guides/traversing-with-pagination>`_
    and the `GraphQl API <https://docs.github.com/en/graphql/guides/using-pagination-in-the-graphql-api>`_.

    You can simply enumerate through instances of this class::

        for repo in user.get_repos():
            print(repo.name)

    If you want to know the total number of items in the list::

        print(user.get_repos().totalCount)

    You can also index them or take slices::

        second_repo = user.get_repos()[1]
        first_repos = user.get_repos()[:10]

    If you want to iterate in reversed order, just do::

        for repo in reversed(user.get_repos()):
            print(repo.name)

    And if you really need it, you can explicitly access a specific page::

        repos = user.get_repos()
        assert repos.is_rest, "get_page not supported by the GraphQL API"

        some_repos = repos.get_page(0)
        some_other_repos = repos.get_page(3)

    You can also iterate over the individual pages, rather than over all items::

        for page in user.get_repos().pages():
            print(f"{len(page)} repos on this page")

    Individual items of this list are fetched in pages. The size of those pages
    is configured via ``per_page`` when creating the :class:`github.MainClass.Github` instance::

        g = github.Github(per_page=100)

    The default page size is 30. The maximum page size is usually 100.

    Paginated lists are returned by ``get_…`` methods. Additionally, some classes have one property
    that is a paginated list, called `paginated property <https://pygithub.readthedocs.io/en/stable/utilities.html#classes-with-paginated-properties>`_.

    You can check if GitHub search returned `incomplete results <https://docs.github.com/en/rest/search/search?apiVersion=2022-11-28#timeouts-and-incomplete-results>`_::

        results = gh.search_code("query")
        if results.incomplete_results:
            print(f"Not sure if {results.totalCount} results are actually all results")

    """

    # v3: move * before firstUrl and fix call sites
    def __init__(
        self,
        contentClass: type[T],
        requester: Requester,
        firstUrl: str | None = None,
        firstParams: dict[str, Any] | None = None,
        *,
        headers: dict[str, str] | None = None,
        list_item: str | list[str] = "items",
        total_count_item: str = "total_count",
        firstData: Any | None = None,
        firstHeaders: dict[str, str | int] | None = None,
        attributesTransformer: Callable[[dict[str, Any]], dict[str, Any]] | None = None,
        graphql_query: str | None = None,
        graphql_variables: dict[str, Any] | None = None,
    ):
        if firstUrl is None and firstData is None and graphql_query is None:
            raise ValueError("Either firstUrl or graphql_query must be given")
        if firstUrl is not None and graphql_query is not None:
            raise ValueError("Only one of firstUrl or graphql_query can be given")
        if graphql_query is not None:
            if not (isinstance(list_item, list) and all(isinstance(item, str) for item in list_item)):
                raise ValueError("With graphql_query given, item_list must be a list of strings")

        firstParams = firstParams or {}

        # we add the per_page parameter if that value is not the default
        # but only if there is no per_page parameter in the firstParams
        if "per_page" not in firstParams and requester.per_page != Consts.DEFAULT_PER_PAGE:
            firstParams["per_page"] = requester.per_page

        self.__requester = requester
        self.__contentClass = contentClass

        self.__is_rest = firstUrl is not None or firstData is not None
        self.__firstUrl = firstUrl
        self.__firstParams: dict[str, Any] = firstParams
        self.__firstData = firstData
        self.__firstHeaders = firstHeaders
        self.__nextUrl = firstUrl
        self.__nextParams: dict[str, Any] = firstParams
        self.__lastUrl: str | None = None
        self.__headers = headers
        self.__list_item = list_item
        self.__total_count_item = total_count_item

        self._reversed = False
        self.__totalCount: int | None = None
        self.__since_pagination = False
        self.__incomplete_results = None
        self._attributesTransformer = attributesTransformer

        self.__graphql_query = graphql_query
        self.__graphql_variables = graphql_variables or {}
        self.__page_info = None

        first_page = None
        if firstData is not None:
            first_page = self._getPage(firstData, firstHeaders)
            # this paginated list contains a single page
            if self.__nextUrl is None and self.__totalCount is None:
                self.__totalCount = len(first_page)
        super().__init__(first_page)

    @property
    def is_rest(self) -> bool:
        return self.__is_rest

    @property
    def is_graphql(self) -> bool:
        return not self.is_rest

    def _transformAttributes(self, element: dict[str, Any]) -> dict[str, Any]:
        if self._attributesTransformer is None:
            return element
        return self._attributesTransformer(element)

    @staticmethod
    def __uses_since(links: dict[str, str]) -> bool:
        if "next" not in links or "last" in links:
            return False
        params = Requester.get_parameters_of_url(links["next"])
        return "since" in params and "page" not in params

    def _fetchFirstElement(self) -> None:
        # fetches the first element only, updates __totalCount and __incomplete_results
        if self.is_rest:
            if self.__since_pagination:
                return
            params = self.__nextParams.copy()
            # set per_page = 1 so the totalCount is just the number of pages
            params.update({"per_page": 1})
            headers, data = self.__requester.requestJsonAndCheck(
                "GET",
                self.__firstUrl,  # type: ignore[arg-type]
                parameters=params,
                headers=self.__headers,
            )
            links = self.__parseLinkHeader(headers)
            lastUrl = links.get("last")

            # update totalCount
            if lastUrl:
                self.__totalCount = int(Requester.get_parameters_of_url(lastUrl)["page"][0])
            elif data and self.__total_count_item in data:
                self.__totalCount = data[self.__total_count_item]
            elif data and self.__uses_since(links):
                # The one-item probe cannot tell us the total. Cache a normal
                # first page instead, in case it contains the entire result.
                if self._couldGrow():
                    self._grow()
                self.__since_pagination = True
            elif data:
                if isinstance(data, dict):
                    data = data[self.__list_item]
                self.__totalCount = len(data)
            else:
                self.__totalCount = 0

            # update incomplete_results
            if data and "incomplete_results" in data:
                self.__incomplete_results = data.get("incomplete_results")
        else:
            variables = self.__graphql_variables.copy()
            if not self._reversed:
                variables["first"] = 1
                variables["after"] = None
            else:
                variables["last"] = 1
                variables["before"] = None

            _, data = self.__requester.graphql_query(self.__graphql_query, variables)  # type: ignore
            pagination = self._get_graphql_pagination(data["data"], self.__list_item)  # type: ignore
            self.__totalCount = pagination.get("totalCount")

    @property
    def totalCount(self) -> int | None:
        """
        Return the total number of items, or None while pages remain on a list
        paginated by a ``since`` cursor without a last page.
        """
        if self.__totalCount is None:
            self._fetchFirstElement()
        if self.__since_pagination and not self._couldGrow():
            return self._fetched_count
        return self.__totalCount

    @property
    def incomplete_results(self) -> bool | None:
        """
        Reflects `incomplete search results
        <https://docs.github.com/en/rest/search/search?apiVersion=2022-11-28#timeouts-and-incomplete-results>`_
        """
        # we deliberately check __totalCount here as well to check if any page has ever been fetched
        # because __incomplete_results may not get updated by _fetchFirstElement()
        if self.__incomplete_results is None and self.__totalCount is None:
            self._fetchFirstElement()
        return self.__incomplete_results

    def _getLastPageUrl(self) -> str | None:
        headers, data = self.__requester.requestJsonAndCheck(
            "GET",
            self.__firstUrl,  # type: ignore[arg-type]
            parameters=self.__nextParams,
            headers=self.__headers,
        )
        links = self.__parseLinkHeader(headers)
        return links.get("last")

    @property
    def reversed(self) -> PaginatedList[T]:
        r = PaginatedList(
            self.__contentClass,
            self.__requester,
            self.__firstUrl,
            self.__firstParams,
            headers=self.__headers,
            list_item=self.__list_item,
            total_count_item=self.__total_count_item,
            firstData=self.__firstData,
            firstHeaders=self.__firstHeaders,
            attributesTransformer=self._attributesTransformer,
            graphql_query=self.__graphql_query,
            graphql_variables=self.__graphql_variables,
        )
        r.__reverse()
        return r

    def __reverse(self) -> None:
        self._reversed = True
        if self.is_rest:
            if self.__lastUrl is None:
                self.__lastUrl = self._getLastPageUrl()
            if self.__lastUrl:
                if self.__lastUrl != self.__firstUrl:
                    super()._clear()
                    self.__nextUrl = self.__lastUrl
                    if self.__nextParams:
                        # #2929: remove all parameters from self.__nextParams contained in self.__nextUrl
                        self.__nextParams = {
                            k: v
                            for k, v in self.__nextParams.items()
                            if k not in Requester.get_parameters_of_url(self.__nextUrl).keys()
                        }
            super()._reverse()

    # To support Python's built-in `reversed()` method
    def __reversed__(self) -> PaginatedList[T]:
        return self.reversed

    def _couldGrow(self) -> bool:
        return (
            self.is_rest
            and self.__nextUrl is not None
            or self.is_graphql
            and (
                self.__page_info is None
                or not self._reversed
                and self.__page_info["hasNextPage"]
                or self._reversed
                and self.__page_info["hasPreviousPage"]
            )
        )

    def _get_graphql_pagination(self, data: dict[str, Any], path: list[str]) -> dict[str, Any]:
        for item in path:
            if item not in data:
                raise RuntimeError(f"Pagination path {path} not found in data: {self.paths_of_dict(data)}")
            data = data[item]
        return data

    def _fetchNextPage(self) -> Page[T]:
        if self.is_rest:
            # REST API pagination
            headers, data = self.__requester.requestJsonAndCheck(
                "GET",
                self.__nextUrl,  # type: ignore[arg-type]
                parameters=self.__nextParams,
                headers=self.__headers,
            )
            data = data if data else []
            return self._getPage(data, headers)
        else:
            # GraphQL API pagination
            variables = self.__graphql_variables.copy()
            if not self._reversed:
                variables["first"] = self.__requester.per_page
                if self.__page_info is not None:
                    variables["after"] = self.__page_info["endCursor"]
            else:
                variables["last"] = self.__requester.per_page
                if self.__page_info is not None:
                    variables["before"] = self.__page_info["startCursor"]

            headers, data = self.__requester.graphql_query(self.__graphql_query, variables)  # type: ignore

            pagination = self._get_graphql_pagination(data["data"], self.__list_item)  # type: ignore
            return self._getPage(pagination, headers)

    def _getPage(self, data: Any, headers: dict[str, str | int] | None) -> Page[T]:
        if self.is_rest:
            self.__nextUrl = None  # type: ignore
            if len(data) > 0:
                links = self.__parseLinkHeader(headers)  # type: ignore
                if self._reversed:
                    if "prev" in links:
                        self.__nextUrl = links["prev"]
                elif "next" in links:
                    self.__nextUrl = links["next"]
                    if self.__uses_since(links):
                        self.__since_pagination = True
                if "last" in links:
                    self.__lastUrl = links["last"]
            self.__nextParams = {}
            if "incomplete_results" in data:
                self.__incomplete_results = data.get("incomplete_results")
            if self.__list_item in data:
                if self.__total_count_item in data:
                    self.__totalCount = data[self.__total_count_item]
                data = data[self.__list_item]
            content = [
                self.__contentClass(self.__requester, headers, self._transformAttributes(element))  # type: ignore
                for element in data
                if element is not None
            ]
            if self._reversed:
                content = content[::-1]
            return Page(content, self.__requester, headers)
        else:
            if "pageInfo" not in data:
                raise RuntimeError(f"Query must provide pagination with pageInfo:\n{self.__graphql_query}")

            self.__page_info = data["pageInfo"]
            if any(
                item not in self.__page_info  # type: ignore
                for item in ["startCursor", "endCursor", "hasNextPage", "hasPreviousPage"]
            ):
                raise RuntimeError(f"Query must provide pagination with pageInfo\n{self.__graphql_query}")

            if self.__totalCount is None:
                if "totalCount" not in data:
                    raise RuntimeError(f"Query must provide totalCount\n{self.__graphql_query}")
                self.__totalCount = data["totalCount"]

            if "nodes" not in data:
                raise RuntimeError(
                    f"No nodes found under pagination path {self.__list_item}: {self.paths_of_dict(data)}"
                )

            nodes = data["nodes"]
            if self._reversed:
                nodes = nodes[::-1]
            return Page(
                [
                    self.__contentClass(self.__requester, headers, element)  # type: ignore
                    for element in nodes
                    if element is not None
                ],
                self.__requester,
                headers,
            )

    def __parseLinkHeader(self, headers: dict[str, str | int]) -> dict[str, str]:
        links = {}
        if "link" in headers and isinstance(headers["link"], str):
            linkHeaders = headers["link"].split(", ")
            for linkHeader in linkHeaders:
                url, rel, *rest = linkHeader.split("; ")
                url = url[1:-1]
                rel = rel[5:-1]
                links[rel] = url
        return links

    def get_page(self, page: int) -> Page[T]:
        if self.is_graphql:
            raise RuntimeError("Not supported for GraphQL pagination")

        params = dict(self.__firstParams)
        if page != 0:
            params["page"] = page + 1
        if self.__requester.per_page != Consts.DEFAULT_PER_PAGE:
            params["per_page"] = self.__requester.per_page
        headers, data = self.__requester.requestJsonAndCheck(
            "GET",
            self.__firstUrl,  # type: ignore[arg-type]
            parameters=params,
            headers=self.__headers,
        )

        if self.__list_item in data:
            if self.__total_count_item in data:
                self.__totalCount = data[self.__total_count_item]
            if "incomplete_results" in data:
                self.__incomplete_results = data.get("incomplete_results")
            data = data[self.__list_item]
        return Page(
            [self.__contentClass(self.__requester, headers, self._transformAttributes(element)) for element in data],
            self.__requester,
            headers,
        )

    @classmethod
    def override_attributes(cls, overrides: dict[str, Any]) -> Callable[[dict[str, Any]], dict[str, Any]]:
        def attributes_transformer(element: dict[str, Any]) -> dict[str, Any]:
            # Recursively merge overrides with attributes, overriding attributes with overrides
            element = cls.merge_dicts(element, overrides)
            return element

        return attributes_transformer

    @classmethod
    def merge_dicts(cls, d1: dict[str, Any], d2: dict[str, Any]) -> dict[str, Any]:
        # clone d1
        d1 = d1.copy()
        for k, v in d2.items():
            if isinstance(v, dict):
                d1[k] = cls.merge_dicts(d1.get(k, {}), v)
            else:
                d1[k] = v
        return d1

    @classmethod
    def paths_of_dict(cls, d: dict) -> dict:
        return {key: cls.paths_of_dict(val) if isinstance(val, dict) else None for key, val in d.items()}
