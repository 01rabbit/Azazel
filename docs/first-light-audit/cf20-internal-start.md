# CF-20 内部 First Light 開始判定

**2026-12-14 のオーナー決定により、正式試験は試験機の現在の状態で行う。** 固定版の候補（Nexus `a4f2249`・Edge 0.2.0）は取りやめ、試験機を入れ直さない。試験機は承認済みの起動で Edge 0.2.2 をすでに有効にしており、巻き戻し防止の下限が 0.2.2 になっている。0.2.0 の候補はこの下限で正しく拒否された。古い候補に戻すために環境を作り直さず、新しい実装に合わせて本票と[実機手順](cf20-internal-runbook.md)を書き換えた。[オーナー決定](https://github.com/01rabbit/Azazel-Nexus/issues/598#issuecomment-7682888108)

## 対象（2026-12-14 以降）

対象は、Debian 13 amd64 を導入し、commissioning と activation を済ませた既存の試験機である。ゲートウェイ単独構成で、WAN は有線、Wi-Fi は保護 AP に割り当てる。

| 項目 | 値 |
| --- | --- |
| Nexus | 2026-12-14 に取得した main の試験対象 `6761f0c54fc252583f6f53804612dcf4aa320984`。実機の直近の導入記録は `a55b38e0`。固定対象との一致は実機で確認する |
| Edge Core | 0.2.2 amd64。生産元は Azazel-Edge `a976d49fb196456167fac7096263f9b82c940101`（[Azazel-Edge#635](https://github.com/01rabbit/Azazel-Edge/pull/635)） |
| Edge の payload | `azazel-edge-core-0.2.2-x86_64.tar.gz`、SHA-256 `f763b5ac4dd6bb2b9fa5c8a7ff4310c2bb9060f242c517193455344a3205fa54` |
| Edge の manifest | SHA-256 `0e115182cdef01129aa44e1e9711fd5d44fb25702c12d7d6f82e50fa930e597e` |
| Edge の分離署名 | SHA-256 `d8ad911f7b1dbed88a3a28eb3c5f503b60e6ec01a7c947171cfc289de3123e82`。`azazel-edge-release` 発行元（公開鍵 `dd62728793f94ea8edb18c125891b59b86781cd2cb62a504dd861066a81edb46`）による |
| Edge の release wrapper | SHA-256 `d90560f49584cab420953a9f892533c8584bad76c2a5b44fca4ce2691b5d99b4` |
| Suricata | Debian `1:7.0.10-1+deb13u4`（試験機に導入済みの版。選定済みの版と同じ） |

値の出所は、Nexus `main` の[オフライン導入手順](https://github.com/01rabbit/Azazel-Nexus/blob/6761f0c54fc252583f6f53804612dcf4aa320984/docs/hil-runbooks/offline-install.md)と、試験機の `/opt/azazel/edge-core` で読み取った manifest・payload・署名のハッシュである。

## 同一性の確認（配布 verifier に代わるもの）

旧候補の配布 verifier（`tools/verify_cf20_delivery.py` に 4 ファイルを渡す手順）は、受渡しから導入する場合の手順であり、導入済みの試験機には適用しない。代わりに、試行の開始時に次を確認して試行記録に残す。

1. **Nexus**：導入したコミットを、導入時の記録（`git archive` に使ったコミットと `packaging/install.sh --gateway` の結果）で確認する。本表のコミットと異なれば、正式試験を保留し、実測値を記録してオーナーに判断を戻す。
2. **Edge**：`azazel-nexus status` の Edge の節で、`version_matches` と `digest_matches` が合格し、発行元の認証が `azazel-edge-release` で成立していることを確認する。payload・manifest・署名のハッシュを上表と照合する。
3. **発行元の信頼設定**：`/etc/azazel/edge-issuer/issuer.json` の公開鍵が上表と一致し、root 所有であることを確認する。巻き戻し防止の下限（0.2.2）を記録する。
4. **activation**：現在の承認の世代、期限、付与されたユニットを記録する。期限が試行の期間に足りなければ、試行の前に承認を更新する。

いずれかが一致しない、または確認できない場合は正式試験を保留する。

## オーナー決定（2026-12-14）

- **#83 の採否と監査の引き継ぎ。** 旧候補のバイト列に対して行った #83 の採否と監査は、そのまま Edge 0.2.2 と Nexus `a55b38e0` に引き継ぎ、その結果を使う。差分の監査は行わない。

## 未確定（オーナーの判断が要るもの）

- 上記監査判断の対象は `a55b38e0`。新しい固定コミットまでの差分（Nexus #616・#618）について、内部試験への適用判断を試行記録に添える。

- **試験の範囲に含めないユニットの扱い。** 試験機では、First Light の I0〜I3（観測のみの Edge Core）を超えるユニットが動いている。WAN 側の Edge の enforcement、おとり（decoy）、M.I.O. の助言、試作の画面などである。正式試験の間これらを止めるか、動かしたまま範囲外として記録するかを決める。
- **HG-01 の扱い。** 入れ直さないため、クリーンな導入直後の記録は取れない。適用外とするか、grant を取り下げた再起動で代わりの記録を取るかを決める。
- **正式試験の実施日。** activation の承認の期限との関係で決める。

## 取りやめた候補（2026-12-14 まで、記録として保持）

以下は固定版の候補（Nexus `a4f2249`・Edge 0.2.0）に対する判定である。2026-12-14 のオーナー決定で取りやめた。証跡と承認記録は書き換えずに残す。
対象はオーナーが選定した Debian 13 amd64 Wi-Fi 候補だけです。対象機種は Panasonic CF-20E0193VJ（8 GiB）です。開始可否と実機上の合否は別に記録します。[対象範囲の決定](https://github.com/01rabbit/Azazel/issues/83) · [選定記録](evidence/gateway/cf20-wifi-nomination.json)

**選定候補のソフトウェア再演は合格。内部受渡しとレビュー完了を条件に、実機段階へ進める。** 有線 WAN、保護有線 LAN、保護 WPA2 AP の両端末から、署名済み Edge → インシデント → 説明 → CLI・UI・永続監査までを確認した。AP 喪失時に旧入力を拒否し、同じ起動中の再接続では停止を維持した。再起動で新しい取得世代に切り替わり、旧入力を拒否しつつ両経路で新規イベントを受理した。[ゲートウェイ試験結果](cf20-internal-gateway.md)

この判定が適用される WAN は有線。Wi-Fi は保護 AP に割り当てる。受動構成で見つかった起動時の状態表示競合は [Nexus #520](https://github.com/01rabbit/Azazel-Nexus/pull/520) に分離した。今回のゲートウェイは専用の状態確認を使用し、受動構成用の表示を合格根拠にしない。候補を入れ替える場合は再選定する。

| 判定項目 | 結果・証跡 |
| --- | --- |
| 候補の真正性 | 合格。オーナーが指定した候補明細と4ファイルを照合。Edge 署名は独立した承認鍵で検証し、改変時の拒否も確認。[照合結果](cf20-internal-identity.md) |
| 機能採否 | 決定済み。選定済み Suricata を使用し、その他8候補の追加導入は今回不要。[オーナー決定](attestations/cf20-first-light-owner-decision.json) |
| 適用条件・通知 | [投入物と受渡し条件](cf20-internal-terms.md) · [wheel の補足通知](cf20-internal-notices.md) |
| 検知経路 | [選定バイナリのルールと正常な試験通信](cf20-internal-rules.md) |
| 同一候補の VM 試験 | [導入・受動構成](cf20-internal-vm.md) · [保護ゲートウェイ構成](cf20-internal-gateway.md) |
| 実機で記録する事項 | [配線・操作・中止条件・記録票](cf20-internal-runbook.md) |

### 正式試験に進む条件

1. **ソフトウェア試験は完了。** 起動・再取得・経路喪失の VM 実測に加え、選定済み Nexus の topology、source proof、HIL evidence の3スイート42件が合格。役割の取り違え・必要なリンク欠落・ブリッジ構成変化の拒否を含む。
2. **内部受渡しを一度に完了する。** Core の原文通知は受領済み。Nexus wheel 補足 ZIP を同一オーナーの Nexus 媒体に添付し、独立した SHA-256 を照合する。各補足資料は検証対象の4ファイルを置くディレクトリの外に保管する。保守的に含めた Rust/ネイティブ依存と調査限界を、内部利用の判断に明記する。
3. **機材条件とソフトウェア条件を別々に記録する。** 正式な実機操作には既存の実機作業承認を確認する。実 NIC の識別、実機の issuer・失効・rollback 状態、現場配線と管理復旧の確認は実機票に記入する。HG-07 は commissioning 後に、当該試行の署名済み承認と世代に対して発行する。オーナーの候補指定や本資料のレビューを試行受領証として使用しない。

内部受渡しの照合結果とレビューを試行記録に付け、この判定に対応するマージ済みコミットに固定した索引を参照する。照合に失敗した場合は正式試験を保留する。他機種・過去版・外部公開の監査はシリーズ側で追跡する。

#### Mac に一括で受け取る

Cloud の既存の私用引き渡しディレクトリ `/workspace/shared/first-light-handoff/cf20-internal-first-light-a4f2249` に、候補明細、選定4ファイル、wheel 通知 ZIP を用意した。Mac の Downloads に受領済みの2つの Edge ZIP はそのまま使用する。Debian Live は公式配布元の署名を別途照合する。受領後は次の照合を行い、実機へ渡す際に [正式 verifier を含む手順](cf20-internal-runbook.md) を使用する。

```sh
cd ~/Downloads/cf20-internal-first-light-a4f2249
shasum -a 256 -c <<'SUMS'
b696df90abb5a92ac7960d97a580ef09efded135a88ae31c67ab190ac5fafb48  nomination.json
59659ad4666ec9604cc186554d10b84ff655d55f58203f8609fefd65b76a280e  files/nexus-a4f2249-qa-signed-edge.tar.gz
8c965735eceb1631a9097af9bd8344e05a8e338e3347b46ef961cd5b52be00eb  files/azazel-edge-core-0.2.0-x86_64.release.tar.gz
750609bea877031f05edc7f91bdff6200f5c95bccd248ce26188ad14dcf6b65b  files/gateway-prereqs-debian13-amd64-wifi.tar
2f305e8a8dbe4678b891c40c43c652a4fe3199acb5e9452ea4e365429d4cb43b  files/debian-wifi-amd64-recipient.json
381192d56c09eb0fe4b2f357a460e2bcf969c3acbcd333a848e0ed0a4a93cec0  supplements/cf20-wheel-notices.zip
SUMS
```
