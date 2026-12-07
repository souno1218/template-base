"""お手本のコード。

プロジェクトの機能ができたら、テスト (tests/test_allocation.py) と一緒に消してよい。
"""


def split_evenly(total: int, count: int) -> list[int]:
    """total を count 個の整数に、なるべく均等に分ける。割り切れない分は、先頭から 1 ずつ配る。"""
    if count <= 0:
        msg = "count は 1 以上"
        raise ValueError(msg)
    base, extra = divmod(total, count)
    return [base + 1 if index < extra else base for index in range(count)]
