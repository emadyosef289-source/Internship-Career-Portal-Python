class SortingStrategy:

    def sort(self, listings):
        raise NotImplementedError


class DefaultSorting(SortingStrategy):

    def sort(self, listings):
        return listings


class DeadlineSorting(SortingStrategy):

    def sort(self, listings):
        return sorted(
            listings,
            key=lambda listing: listing["Deadline"]
        )


class AlphabeticalSorting(SortingStrategy):

    def sort(self, listings):
        return sorted(
            listings,
            key=lambda listing: listing["Title"].lower()
        )


def get_strategy(sort_by):

    if sort_by == "deadline":
        return DeadlineSorting()

    if sort_by == "alphabetical":
        return AlphabeticalSorting()

    return DefaultSorting()