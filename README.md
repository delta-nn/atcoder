# AtCoder 精進環境（Python / PyPy、Windows）

## 最初に1回だけ

1. このフォルダを好きな場所に置き、VSCodeで開きます。
2. VSCodeのターミナルで次を実行します。PyPy 3.11 と、AtCoderのジャッジにもある `ac-library-python`・`sortedcontainers` が、このフォルダの中（`.venv`）に入ります。

   ```
   winget install --id=astral-sh.uv -e
   ```

   ターミナルを開き直してから、

   ```
   .\setup.bat
   ```

3. ブラウザに拡張機能 [Competitive Companion](https://github.com/jmerle/competitive-companion) を入れます（Chrome / Firefox）。
4. いつもの書き出しがあれば `template.py` に書いておきます。新しい問題の `main.py` に毎回入ります。

## 1問解く流れ

| すること | コマンド | VSCode |
|---|---|---|
| 問題とサンプルを受け取る | `.\ac get` を実行し、問題（またはコンテストの問題一覧）のページで拡張の＋を押す | タスク「AC: 問題を受信」 |
| `contests\abc400\a\main.py` を書く | | |
| サンプルを試す | `.\ac test abc400 a` | main.py を開いて `Ctrl+Shift+B` |
| 提出準備 | `.\ac submit abc400 a` | タスク「AC: 提出準備」 |

`submit` はサンプルが全部通ったときだけ、提出用コードをクリップボードに入れて提出ページを開きます。貼り付けて、言語に PyPy を選び、提出ボタンを押すのは自分で行います。

- 小数の答え: `.\ac test abc400 a --eps 1e-6`
- 拡張を使わない場合: `.\ac new abc400` で a〜g のフォルダを作り、`tests\1.in` と `tests\1.out` に貼り付けます。
- WAの原因がわからない場合: 問題フォルダに `gen.py`（引数のシードから入力を作って出力）と `naive.py`（遅くても正しい解）を書き、`.\ac stress abc400 a` を実行します。答えが食い違う入力を探して `tests\stress.in` に保存します。

## ライブラリ

`main.py` に `from lib.graph import dijkstra` のように書くと、`test` と `submit` のときに `lib/graph.py` の中身が自動で埋め込まれます。`import lib.graph`、`as`、`*` は使えません。

| ファイル | 中身 |
|---|---|
| `graph` | `bfs`（多始点）、`dijkstra`、`restore_path`、`topological_sort` |
| `tree` | `Tree`（親・深さ・部分木サイズ・LCA・距離）、`rerooting`（全方位木DP） |
| `weighted_dsu` | `WeightedDSU`（重み付きUnionFind） |
| `comb` | `Comb`（mod での C / P / H） |
| `primes` | `min_factor_table`、`factorize`、`divisors` |
| `cumsum2d` | `CumSum2D` |
| `search` | `binary_search`（答えの二分探索） |
| `sequence` | `compress`（座標圧縮）、`run_length`、`lis`、`inversions`（転倒数） |
| `rolling_hash` | `RollingHash`、`lcp` |
| `xor_basis` | `XorBasis` |

次のものはジャッジに入っているので、`lib` には作っていません。

```python
from atcoder.dsu import DSU                  # UnionFind
from atcoder.fenwicktree import FenwickTree  # BIT
from atcoder.segtree import SegTree
from atcoder.lazysegtree import LazySegTree
from atcoder.scc import SCCGraph
from atcoder.maxflow import MFGraph
from sortedcontainers import SortedList      # C++ の multiset の代わり
```

### 自分で書いたコードは `my` へ

自分で書いた関数は `my/名前.py` に置き、`from my.名前 import 関数名` で使います。埋め込みの仕組みは `lib` と同じです。`my` はGitの対象外なので公開されず、提出コードにURLも入りません。生成AIに書かせたコードを使うときは、`my` ではなく `lib` に置いて公開してください。

テストは `.venv\Scripts\python -m unittest discover tests` で動きます。

## コンテストで使うときの注意

`lib` は Claude（生成AI）が書いたコードです。[AtCoderの生成AIルール](https://info.atcoder.jp/entry/llm-rules-ja)では、開催中のABC / ARC / AGCで生成AI製のコードを使うには、次の両方が必要です。

1. コンテスト開始前に、第三者が見られる形でWebに公開しておく（公開GitHubリポジトリなど）
2. 提出コードに、その公開先のURLを書く

公開先は `config.json` の `library_url` に書いてあり、`lib` を使った提出コードの先頭に自動で入ります。公開を確認できないとき（非公開のまま、オフラインなど）は、`submit` が注意を表示します。`lib` を直したり足したりしたときは、次のコンテストの前にpushしてください。

`contests/`（自分の解答と問題のサンプル）は、開催中の解答を誤って公開しないようにGitの対象から外してあります。

過去問の練習には、この制限はありません。`atcoder` と `sortedcontainers` はジャッジ側のライブラリなので、公開の手続きなしで使えます。

開催中はCopilotなどのAI補完も禁止です。このフォルダでは `.vscode/settings.json` でVSCodeのAI機能とCopilotを切ってあります。ほかのAI拡張を使っている場合は、自分で切ってください。

## C++を足すとき

`contests` の構成とサンプルはそのまま使えます。`ac.py` は今のところ `main.py` だけを実行するので、C++で書き始めるときにコンパイルと実行の処理を足します。
