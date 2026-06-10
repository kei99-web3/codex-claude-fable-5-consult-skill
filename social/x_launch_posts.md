# X Launch Post Drafts

External posting requires explicit approval in the user's own X workflow. These drafts are copy-ready but not posted by this repository.

## Recommended Single Post

```text
CodexからClaude Fable 5を使いやすくするSkillを公開しました。

ポイントは「ただ呼べる」ではなく、Fableに渡す文脈を圧縮して、外部レビュー担当として使いやすくすること。

前提:
・CodexからClaude Code CLIを実行できる
・自分のClaude/Fable権限を使う
・僕のAPIやキーは経由しない

https://github.com/kei99-web3/codex-claude-fable-5-consult-skill
```

## Thread Version

### Post 1

```text
Codexを使っている人向けに、Claude Fable 5を簡単に呼び出すSkillを公開しました。

やりたいことはシンプルで、Codexの作業中に「この判断、Fableにもレビューさせたい」をすぐ実行できるようにすることです。

https://github.com/kei99-web3/codex-claude-fable-5-consult-skill
```

### Reply 1

```text
大事なのは、僕のAPIを叩く仕組みではないこと。

このSkillは各ユーザーのローカル `claude` CLIを呼びます。

つまり前提は:
・CodexからClaude Code CLIを実行できる
・Claude Codeに自分のアカウントでログイン済み
・claude-fable-5へのアクセス権がある

利用分は自分のClaude側に乗ります。
```

### Reply 2

```text
売りは、Fableを呼ぶだけではなく「渡す文脈を圧縮する」ことです。

作業ディレクトリを丸ごと読ませるのではなく、必要なファイルだけをPrompt Packにまとめる。

Fableには、長い作業ログではなく「判断に必要な圧縮済みコンテキスト」を渡す設計にしました。
```

### Reply 3

```text
入れているもの:
・fable / fable-5 → claude-fable-5へ補正
・UTF-8 PromptFile経由で送信
・max-budget-usd
・no-execute preflight
・JSON保存 + Markdown抽出
・secret-like promptのブロック
・token-conscious prompt packer

Codexの外部レビュー担当としてFableを使う小さな道具です。
```

## Short Variant

```text
CodexからClaude Fable 5を呼ぶSkillを公開しました。

各ユーザー自身のClaude Code CLI / Fable権限を使う形で、僕のAPIは経由しません。

特に重視したのは、長い文脈をそのまま投げず、必要な情報だけを圧縮してFableにレビューさせること。

https://github.com/kei99-web3/codex-claude-fable-5-consult-skill
```
