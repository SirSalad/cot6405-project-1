import sys

###############################################################################
# Naive Recursive (Divide-and-Conquer) Approach
###############################################################################
def naive_recursive_edit_distance(source, target, cost_insert, cost_delete, cost_sub, cost_trans):
    """
    Naive recursive implementation for computing the edit distance.
    (Returns only the cost.)

    Parameters:
      source (str): The source string to transform.
      target (str): The target string we want to end up with.
      cost_insert (int): The cost for performing an insertion operation.
      cost_delete (int): The cost for performing a deletion operation.
      cost_sub (int): The cost for performing a substitution operation.
      cost_trans (int): The cost for performing a transposition operation.

    Returns:
      int: The minimum edit distance (total cost) to transform `source` into `target`.
    """
    len_source = len(source)
    len_target = len(target)

    # Base case -- if source is empty, insert target
    if len_source == 0:
        return len_target * cost_insert
    # Base case -- if target is empty, delete source
    if len_target == 0:
        return len_source * cost_delete


    # If last characters are the same, recurse on the rest
    if source[-1] == target[-1]:
        return naive_recursive_edit_distance(source[:-1], target[:-1], cost_insert, cost_delete, cost_sub, cost_trans)

    # Find the costs of ops and take the cheapest option
    cost_s = naive_recursive_edit_distance(source[:-1], target[:-1], cost_insert, cost_delete, cost_sub, cost_trans) + cost_sub
    cost_d = naive_recursive_edit_distance(source[:-1], target, cost_insert, cost_delete, cost_sub, cost_trans) + cost_delete
    cost_i = naive_recursive_edit_distance(source, target[:-1], cost_insert, cost_delete, cost_sub, cost_trans) + cost_insert

    min_cost = min(cost_s, cost_d, cost_i)

    # Cost of transposition
    if len_source >= 2 and len_target >= 2 and source[-1] == target[-2] and source[-2] == target[-1]:
        cost_t = naive_recursive_edit_distance(source[:-2], target[:-2], cost_insert, cost_delete, cost_sub, cost_trans) + cost_trans
        min_cost = min(min_cost, cost_t)

    return min_cost

###############################################################################
# Iterative (Bottom-Up) DP Approach with Backtracking
###############################################################################
def iterative_edit_distance(source, target, cost_insert, cost_delete, cost_sub, cost_trans):
    """
    Iterative DP solution to compute the edit distance and reconstruct
    the final transformed string via backtracking.

    Parameters:
      source (str): The source string to transform.
      target (str): The target string we want to end up with.
      cost_insert (int): The cost for performing an insertion operation.
      cost_delete (int): The cost for performing a deletion operation.
      cost_sub (int): The cost for performing a substitution operation.
      cost_trans (int): The cost for performing a transposition operation.

    Returns:
      tuple of (int, str):
        - The minimum edit distance (int).
        - The final transformed string (str) obtained from backtracking,
          which should match `target` if everything is correct.
    """
    len_source = len(source)
    len_target = len(target)

    # Init dp
    dp = [[0] * (len_target + 1) for _ in range(len_source + 1)]
    for i in range(len_source + 1):
        dp[i][0] = i * cost_delete
    for j in range(len_target + 1):
        dp[0][j] = j * cost_insert

    # Run dp
    for i in range(1, len_source + 1):
        for j in range(1, len_target + 1):
            # Find the costs of ops and take the cheapest option
            cost_s = 0 if source[i - 1] == target[j - 1] else cost_sub

            min_cost = min(
                dp[i - 1][j] + cost_delete,
                dp[i][j - 1] + cost_insert,
                dp[i - 1][j - 1] + cost_s
            )

            # Cost of transposition
            if i >= 2 and j >= 2 and source[i - 1] == target[j - 2] and source[i - 2] == target[j - 1]:
                min_cost = min(min_cost, dp[i - 2][j - 2] + cost_trans)

            dp[i][j] = min_cost

    dp_cost = dp[len_source][len_target]

    # Backtrack to reconstruct the final transformed string
    final_string_list = []
    i, j = len_source, len_target
    while i > 0 or j > 0:
        cost_s_check = cost_sub if not (i > 0 and j > 0 and source[i - 1] == target[j - 1]) else 0

        # Transposition
        if i >= 2 and j >= 2 and source[i-1] == target[j-2] and source[i-2] == target[j-1] and dp[i][j] == dp[i-2][j-2] + cost_trans:
            final_string_list.append(target[j - 1])
            final_string_list.append(target[j - 2])
            i -= 2
            j -= 2
        # Match or Substitution
        elif i > 0 and j > 0 and dp[i][j] == dp[i - 1][j - 1] + cost_s_check:
            final_string_list.append(target[j - 1])
            i -= 1
            j -= 1
        # Deletion
        elif i > 0 and dp[i][j] == dp[i - 1][j] + cost_delete:
            i -= 1
        # Insertion
        elif j > 0 and dp[i][j] == dp[i][j - 1] + cost_insert:
            final_string_list.append(target[j - 1])
            j -= 1
        else:
            if j > 0:
                final_string_list.append(target[j - 1])
                j -= 1
            elif i > 0:
                i -= 1

    final_string = "".join(reversed(final_string_list))
    return dp_cost, final_string

###############################################################################
# Memoized (Top-Down) DP Approach with Backtracking
###############################################################################
def memoized_edit_distance(source, target, cost_insert, cost_delete, cost_sub, cost_trans, memo=None):
    """
    Top-down DP solution with memoization that computes both the edit distance
    and reconstructs the final transformed string via backtracking.

    Parameters:
      source (str): The source string to transform.
      target (str): The target string we want to end up with.
      cost_insert (int): The cost for performing an insertion operation.
      cost_delete (int): The cost for performing a deletion operation.
      cost_sub (int): The cost for performing a substitution operation.
      cost_trans (int): The cost for performing a transposition operation.
      memo (dict, optional): A cache (memoization dictionary) used to store
        previously computed edit distances for subproblems. Defaults to None.

    Returns:
      tuple of (int, str):
        - The minimum edit distance (int).
        - The final transformed string (str) obtained through recursive
          backtracking, which should match `target`.
    """
    sys.setrecursionlimit(
        max(
            sys.getrecursionlimit(),
            len(source) + len(target) + 100
        )
    )

    if memo is None:
        memo = {}

    def solve(i, j):
        """
        i: current length of source
        j: current length of target
        """
        state = (i, j)
        if state in memo:
            return memo[state]

        # Base Cases
        if i == 0:
            # If source is empty, insert all characters of target[:j]
            return j * cost_insert, target[:j]
        if j == 0:
            # If target is empty, delete all characters of source[:i]
            return i * cost_delete, ""

        # Last characters match (cost=0)
        if source[i-1] == target[j - 1]:
            dist, path = solve(i - 1, j - 1)
            res = (dist, path + target[j - 1])
            memo[state] = res
            return res

        # Substitution
        sub_dist, sub_path = solve(i - 1, j - 1)
        best_dist = sub_dist + cost_sub
        best_path = sub_path + target[j - 1]

        # Insertion
        ins_dist, ins_path = solve(i, j - 1)
        if ins_dist + cost_insert < best_dist:
            best_dist = ins_dist + cost_insert
            best_path = ins_path + target[j - 1]

        # Deletion
        del_dist, del_path = solve(i - 1, j)
        if del_dist + cost_delete < best_dist:
            best_dist = del_dist + cost_delete
            best_path = del_path

        # Transposition
        if i >= 2 and j >= 2 and source[i - 1] == target[j - 2] and source[i - 2] == target[j - 1]:
            trans_dist, trans_path = solve(i - 2, j - 2)
            if trans_dist + cost_trans < best_dist:
                best_dist = trans_dist + cost_trans
                best_path = trans_path + target[j-2:j]

        memo[state] = (best_dist, best_path)
        return memo[state]

    return solve(len(source), len(target))
