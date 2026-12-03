
"""Cross-validation designs for the LeakCheck EEG leakage audit.

Every generator returns a list of REPEATS. Each repeat is a list of
(train_idx, test_idx) folds.

Single-pass designs have one repeat. Random designs have multiple repeats.

Designs:
    D1/D2  Random k-fold (shuffled / stratified)
    D1m    Random k-fold with k equal to the number of groups
    D1s    Size- and class-matched random partition
    D3     Leave-one-group-out (typically runs)
    D4     Chronological holdout
    D4b    Expanding-window forward chaining
    D5     Chronological holdout with a gap
    D6     Leave-one-session-out

Important:
    Group-disjoint validation is appropriate for D3/D6, but NOT for
    random trial-level designs such as D1/D2/D1s.
"""

import numpy as np
from sklearn.model_selection import KFold, StratifiedKFold


_MAX_RANDOM_STATE = 2**32 - 1


def _as_1d(values, name, allow_empty=False):
    """Convert input to a one-dimensional NumPy array."""
    arr = np.asarray(values)

    if arr.ndim != 1:
        raise ValueError(f"{name} must be one-dimensional.")

    if not allow_empty and arr.size == 0:
        raise ValueError(f"{name} must not be empty.")

    return arr


def _validate_positive_int(value, name, minimum=1):
    """Validate an integer parameter, excluding booleans."""
    if isinstance(value, (bool, np.bool_)) or not isinstance(
        value, (int, np.integer)
    ):
        raise ValueError(f"{name} must be an integer.")

    if value < minimum:
        raise ValueError(f"{name} must be >= {minimum}.")

    return int(value)


def _validate_seed(seed):
    """Validate a NumPy/scikit-learn-compatible random seed."""
    if isinstance(seed, (bool, np.bool_)) or not isinstance(
        seed, (int, np.integer)
    ):
        raise ValueError("seed must be an integer.")

    seed = int(seed)

    if not 0 <= seed <= _MAX_RANDOM_STATE:
        raise ValueError(
            f"seed must be between 0 and {_MAX_RANDOM_STATE}."
        )

    return seed


def _validate_labels(y, groups=None):
    """Validate labels and optional group assignments."""
    y = _as_1d(y, "y")

    if groups is not None:
        groups = _as_1d(groups, "groups")

        if len(groups) != len(y):
            raise ValueError("y and groups must have equal lengths.")

        if any(x is None for x in groups):
            raise ValueError("groups must not contain missing values.")

        try:
            if np.issubdtype(groups.dtype, np.number):
                if not np.all(np.isfinite(groups)):
                    raise ValueError("groups must not contain NaN or infinity.")
        except TypeError:
            pass

    if any(x is None for x in y):
        raise ValueError("y must not contain missing labels.")

    return y, groups


def _validate_order(n, order):
    """Return stable chronological ordering of trial indices."""
    if isinstance(n, (bool, np.bool_)) or not isinstance(
        n, (int, np.integer)
    ):
        raise ValueError("n must be an integer.")

    n = int(n)

    if n < 1:
        raise ValueError("n must be positive.")

    if order is None:
        return np.arange(n)

    order = _as_1d(order, "order")

    if len(order) != n:
        raise ValueError("order must have exactly n entries.")

    try:
        if np.issubdtype(order.dtype, np.number):
            if not np.all(np.isfinite(order)):
                raise ValueError("order must not contain NaN or infinity.")

        return np.argsort(order, kind="stable")

    except (TypeError, ValueError) as exc:
        raise ValueError("order must contain consistently sortable values.") from exc


def loro_splits(groups):
    """Leave-one-group-out. One repeat."""
    groups = _as_1d(groups, "groups")

    if any(x is None for x in groups):
        raise ValueError("groups must not contain missing values.")

    try:
        unique_groups = np.unique(groups)
    except (TypeError, ValueError) as exc:
        raise ValueError("groups must contain consistently comparable values.") from exc

    if len(unique_groups) < 2:
        raise ValueError("Leave-one-group-out needs at least 2 groups.")

    all_idx = np.arange(len(groups))
    folds = []

    for group in unique_groups:
        test = np.flatnonzero(groups == group)
        train = np.flatnonzero(groups != group)

        if len(train) == 0 or len(test) == 0:
            raise ValueError("Leave-one-group-out produced an empty partition.")

        folds.append((train, test))

    return [folds]


def kfold_repeats(y, k=5, stratified=True, repeats=10, seed=0):
    """Repeated random k-fold validation."""
    y, _ = _validate_labels(y)

    k = _validate_positive_int(k, "k", minimum=2)
    repeats = _validate_positive_int(repeats, "repeats")
    seed = _validate_seed(seed)

    n = len(y)

    if k > n:
        raise ValueError("k cannot exceed the number of trials.")

    if not isinstance(stratified, (bool, np.bool_)):
        raise ValueError("stratified must be True or False.")

    if stratified:
        try:
            _, counts = np.unique(y, return_counts=True)
        except (TypeError, ValueError) as exc:
            raise ValueError("Class labels must be consistently comparable.") from exc

        if len(counts) < 2:
            raise ValueError("Stratified k-fold needs at least 2 classes.")

        if np.min(counts) < k:
            raise ValueError(
                "Every class must contain at least k trials for stratified k-fold."
            )

    if seed + repeats - 1 > _MAX_RANDOM_STATE:
        raise ValueError("seed plus repeats exceeds the supported random-state range.")

    out = []

    for repeat in range(repeats):
        cv_class = StratifiedKFold if stratified else KFold

        cv = cv_class(
            n_splits=k,
            shuffle=True,
            random_state=seed + repeat,
        )

        folds = [
            (np.asarray(tr, dtype=int), np.asarray(te, dtype=int))
            for tr, te in cv.split(np.zeros(n), y if stratified else None)
        ]

        out.append(folds)

    return out


def size_matched_random_repeats(y, groups, repeats=20, seed=0):
    """Random trial-level partitions matching leave-one-group-out fold sizes.

    Within each repeat:
      - Test sets are disjoint.
      - Every trial is tested exactly once.
      - Each group's test fold matches its original group size.
      - Each group's test fold matches its original class counts.
      - Training sets contain all remaining trials.

    The group labels determine allocation sizes only. They are not used
    to constrain the random assignment of individual trials.
    """
    y, groups = _validate_labels(y, groups)

    repeats = _validate_positive_int(repeats, "repeats")
    seed = _validate_seed(seed)

    try:
        group_values = np.unique(groups)
        class_values = np.unique(y)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            "Group and class labels must be consistently comparable."
        ) from exc

    if len(group_values) < 2:
        raise ValueError("Size-matched splitting needs at least 2 groups.")

    all_idx = np.arange(len(y))
    rng = np.random.default_rng(seed)

    # Preserve the original per-group class-count targets.
    targets = {
        group: {
            cls: int(np.sum((groups == group) & (y == cls)))
            for cls in class_values
        }
        for group in group_values
    }

    out = []

    for _ in range(repeats):
        test_by_group = {group: [] for group in group_values}

        for cls in class_values:
            pool = rng.permutation(np.flatnonzero(y == cls))
            start = 0

            for group in group_values:
                count = targets[group][cls]
                selected = pool[start:start + count]

                if len(selected) != count:
                    raise RuntimeError(
                        "Class allocation failed during size-matched partitioning."
                    )

                test_by_group[group].extend(selected.tolist())
                start += count

            if start != len(pool):
                raise RuntimeError(
                    "Not all trials of a class were allocated."
                )

        folds = []
        assigned = []

        for group in group_values:
            test = np.sort(
                np.asarray(test_by_group[group], dtype=int)
            )

            if len(test) == 0:
                raise ValueError(
                    f"Group {group!r} has no trials and cannot form a test fold."
                )

            train = np.setdiff1d(all_idx, test, assume_unique=True)

            # Verify class counts and fold size against the original group.
            if len(test) != int(np.sum(groups == group)):
                raise RuntimeError("Test-fold size does not match its group.")

            for cls in class_values:
                observed = int(np.sum(y[test] == cls))

                if observed != targets[group][cls]:
                    raise RuntimeError(
                        "Test-fold class counts do not match their group."
                    )

            if np.intersect1d(train, test).size:
                raise RuntimeError("Train/test overlap detected.")

            assigned.extend(test.tolist())
            folds.append((train, test))

        assigned = np.asarray(assigned, dtype=int)

        if len(assigned) != len(all_idx):
            raise RuntimeError("Some trials were not assigned exactly once.")

        if not np.array_equal(np.sort(assigned), all_idx):
            raise RuntimeError(
                "Test folds do not form a complete, disjoint partition."
            )

        out.append(folds)

    return out


def _order_index(n, order):
    """Compatibility helper returning stable chronological trial indices."""
    return _validate_order(n, order)


def chrono_holdout(n, test_frac=1 / 3, gap=0, order=None):
    """Chronological holdout with an optional gap before the test block.

    The first (1 - test_frac) fraction forms the training block.
    The next `gap` trials are excluded.
    The remaining trials form the test block.
    """
    idx = _validate_order(n, order)

    if isinstance(test_frac, (bool, np.bool_)) or not isinstance(
        test_frac, (int, float, np.integer, np.floating)
    ):
        raise ValueError("test_frac must be numeric.")

    test_frac = float(test_frac)

    if not np.isfinite(test_frac) or not 0 < test_frac < 1:
        raise ValueError("test_frac must be strictly between 0 and 1.")

    gap = _validate_positive_int(gap, "gap", minimum=0)

    n = len(idx)
    n_train = n - int(round(n * test_frac))

    if n_train < 1:
        raise ValueError("Chronological split leaves an empty training set.")

    if n_train + gap >= n:
        raise ValueError("Gap leaves an empty test set.")

    train = idx[:n_train]
    test = idx[n_train + gap:]

    return [[(np.sort(train), np.sort(test))]]


def forward_chain(n, n_splits=3, gap=0, order=None):
    """Expanding-window chronological validation.

    Divides the ordered trials into n_splits + 1 blocks.
    Each fold trains on all earlier blocks and tests on the next block,
    excluding the first `gap` trials of that test block.
    """
    idx = _validate_order(n, order)

    n_splits = _validate_positive_int(n_splits, "n_splits")
    gap = _validate_positive_int(gap, "gap", minimum=0)

    if n_splits >= len(idx):
        raise ValueError("n_splits must be smaller than the number of trials.")

    blocks = np.array_split(idx, n_splits + 1)

    if any(len(block) == 0 for block in blocks):
        raise ValueError("Forward chaining produced an empty time block.")

    folds = []

    for i in range(1, n_splits + 1):
        train = np.concatenate(blocks[:i])
        test_block = blocks[i]

        if gap >= len(test_block):
            raise ValueError(
                f"Gap removes the entire test block in forward split {i}."
            )

        test = test_block[gap:]

        if len(train) == 0 or len(test) == 0:
            raise ValueError("Forward chaining produced an empty partition.")

        folds.append((np.sort(train), np.sort(test)))

    return [folds]


def session_splits(sessions):
    """Leave-one-session-out. Needs at least two sessions."""
    return loro_splits(sessions)


def validate_splits(
    repeats,
    y,
    groups=None,
    order=None,
    min_gap=None,
    min_test=1,
    group_disjoint=True,
):
    """Validate generated folds.

    Parameters
    ----------
    repeats : list
        List of repeats, each containing (train_idx, test_idx) pairs.
    y : array-like
        Trial labels.
    groups : array-like, optional
        Run/session labels. Used for group-disjoint validation when enabled.
    order : array-like, optional
        Chronological order values, one per trial.
    min_gap : int, optional
        Minimum number of excluded trial positions between train and test.
        Requires `order`.
    min_test : int
        Minimum test-fold size.
    group_disjoint : bool
        True for D3/D6 group-held-out validation.
        False for random trial-level designs such as D1/D2/D1s.
    """
    y = _as_1d(y, "y")

    min_test = _validate_positive_int(min_test, "min_test")

    if not isinstance(group_disjoint, (bool, np.bool_)):
        raise ValueError("group_disjoint must be True or False.")

    if groups is not None:
        groups = _as_1d(groups, "groups")

        if len(groups) != len(y):
            raise ValueError("groups and y must have equal lengths.")

    if order is not None:
        order = _as_1d(order, "order")

        if len(order) != len(y):
            raise ValueError("order and y must have equal lengths.")

        chronological_rank = np.empty(len(order), dtype=int)

        try:
            chronological_rank[np.argsort(order, kind="stable")] = np.arange(
                len(order)
            )
        except (TypeError, ValueError) as exc:
            raise ValueError("order must contain consistently sortable values.") from exc
    else:
        chronological_rank = None

    if min_gap is not None:
        min_gap = _validate_positive_int(min_gap, "min_gap", minimum=0)

        if chronological_rank is None:
            raise ValueError("min_gap validation requires order.")

    if not isinstance(repeats, (list, tuple)) or len(repeats) == 0:
        raise ValueError("repeats must contain at least one repeat.")

    n = len(y)

    for repeat_number, folds in enumerate(repeats):
        if not isinstance(folds, (list, tuple)) or len(folds) == 0:
            raise ValueError(
                f"Repeat {repeat_number} must contain at least one fold."
            )

        for fold_number, fold in enumerate(folds):
            if not isinstance(fold, (list, tuple)) or len(fold) != 2:
                raise ValueError("Each fold must contain train_idx and test_idx.")

            tr = np.asarray(fold[0])
            te = np.asarray(fold[1])

            if tr.ndim != 1 or te.ndim != 1:
                raise ValueError("Train and test indices must be one-dimensional.")

            if not np.issubdtype(tr.dtype, np.integer) or not np.issubdtype(
                te.dtype, np.integer
            ):
                raise ValueError("Train and test indices must be integers.")

            tr = tr.astype(int, copy=False)
            te = te.astype(int, copy=False)

            if len(tr) == 0 or len(te) == 0:
                raise ValueError("Train and test folds must not be empty.")

            if len(np.unique(tr)) != len(tr) or len(np.unique(te)) != len(te):
                raise ValueError("Train or test indices contain duplicates.")

            if np.any(tr < 0) or np.any(tr >= n):
                raise ValueError("Training index is outside the valid range.")

            if np.any(te < 0) or np.any(te >= n):
                raise ValueError("Test index is outside the valid range.")

            if np.intersect1d(tr, te).size:
                raise ValueError("Train and test overlap.")

            if len(te) < min_test:
                raise ValueError("Test fold too small.")

            try:
                if len(np.unique(y[tr])) < 2:
                    raise ValueError("A training fold contains only one class.")
            except TypeError as exc:
                raise ValueError("Training labels must be comparable.") from exc

            if group_disjoint and groups is not None:
                if np.intersect1d(groups[tr], groups[te]).size:
                    raise ValueError("A group appears in both train and test.")

            if min_gap is not None:
                distances = np.abs(
                    chronological_rank[te][:, None]
                    - chronological_rank[tr][None, :]
                )

                nearest_distance = int(distances.min())

                if nearest_distance < min_gap + 1:
                    raise ValueError(
                        f"Gap violated in repeat {repeat_number}, "
                        f"fold {fold_number}: nearest distance is "
                        f"{nearest_distance}."
                    )

    return True


# ---- scikit-learn style wrappers ----

class GappedChronologicalSplit:
    """scikit-learn-style chronological holdout splitter."""

    def __init__(self, test_frac=1 / 3, gap=0):
        self.test_frac = test_frac
        self.gap = gap

    def split(self, X, y=None, groups=None):
        if X is None or len(X) == 0:
            raise ValueError("X must contain at least one trial.")

        for train, test in chrono_holdout(
            len(X), test_frac=self.test_frac, gap=self.gap
        )[0]:
            yield train, test

    def get_n_splits(self, X=None, y=None, groups=None):
        return 1


class SizeMatchedRandomSplit:
    """scikit-learn-style size- and class-matched random splitter."""

    def __init__(self, n_repeats=20, seed=0):
        self.n_repeats = _validate_positive_int(n_repeats, "n_repeats")
        self.seed = _validate_seed(seed)

    def split(self, X, y, groups):
        if X is None or len(X) == 0:
            raise ValueError("X must contain at least one trial.")

        if y is None or groups is None:
            raise ValueError("Both y and groups are required.")

        if len(X) != len(y) or len(X) != len(groups):
            raise ValueError("X, y and groups must have equal lengths.")

        for folds in size_matched_random_repeats(
            y, groups, repeats=self.n_repeats, seed=self.seed
        ):
            for train, test in folds:
                yield train, test

    def get_n_splits(self, X=None, y=None, groups=None):
        if groups is None:
            raise ValueError("groups are required to determine the number of splits.")

        groups = _as_1d(groups, "groups")

        if len(groups) == 0:
            raise ValueError("groups must not be empty.")

        return self.n_repeats * len(np.unique(groups))
