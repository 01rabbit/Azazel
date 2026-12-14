# Panasonic TOUGHBOOK CF-20 First Light 実機手順

対象は CF-20（CF-20E0193VJ）の 8 GiB pilot、Debian 13 amd64 / CPython 3.13、ゲートウェイ単独構成。2026-12-14 のオーナー決定により、導入・commissioning・activation を済ませた既存の試験機で、[開始判定](cf20-internal-start.md)に固定した Nexus と Edge 0.2.3 の状態で行う。入れ直しはしない（[開始判定](cf20-internal-start.md)）。段階 0〜7 はインターネット・社内網から隔離した試験区画で実施する。今回の WAN は有線で隔離した上流役につなぎ、保護有線と保護 AP だけを `br0` に収容する。管理復旧には本体コンソールを使う。試験開始前に実施票へ試行 ID、UTC 時刻、担当・確認者、期待結果、停止条件と保管先を記入する。想定外の結果で停止し、是正後は新しい試行 ID でやり直す。製造番号、恒久 MAC、TPM 識別子、資産番号、鍵、Wi-Fi 資格情報は共有票に記さず、必要な生の証跡はアクセス制限された HIL 保管先に置く。[計画 #478](https://github.com/01rabbit/Azazel-Nexus/issues/478) · [構成 #511](https://github.com/01rabbit/Azazel-Nexus/issues/511) · [実施票](https://github.com/01rabbit/Azazel-Nexus/blob/ecf2ec2edd84a2ac6e373dbb05ba0e9ecbc73f89/docs/first-light-worksheet.md)

## 開始の判定と同一性

- 正式な試行の前に、[開始判定](cf20-internal-start.md)の「同一性の確認」を行い、Nexus のコミット、Edge 0.2.3 の payload・manifest・分離署名のハッシュ、発行元の信頼設定、巻き戻し防止の下限、activation の世代と期限を試行票に記録する。一致しない、または確認できなければ正式試験は保留し、対象の実機項目は未実施と記録する。
- #83 の採否と監査は、2026-12-14 のオーナー決定によりそのまま引き継ぐ。開始判定の「未確定」（範囲外のユニットの扱い、HG-01 の扱い、実施日）がオーナーの判断で埋まるまで、正式な段階 4 以降に進まない。#511 の構成承認と既存の実機作業承認も試行票に添える。[監査 #83](https://github.com/01rabbit/Azazel/issues/83) · [開始ゲート](https://github.com/01rabbit/Azazel-Nexus/blob/ecf2ec2edd84a2ac6e373dbb05ba0e9ecbc73f89/docs/first-light-preparation.md)
- 旧候補の配布 verifier（`tools/verify_cf20_delivery.py`）は受渡しから導入する場合の手順であり、今回は使わない。旧候補（Nexus `a4f2249`・Edge 0.2.0）向けの手順は、このファイルの `bc2efa73fa5594b7c18644aff1247ad683016df8` 時点の版に残っている。

## 並行と直列の区分

独立した試行は並行して進め、試験機の起動・承認・取得点を変える試行だけを順に行う。並行する試行にもそれぞれ試行 ID を付け、同じ時間帯に重なった試行を試行票に記録する。

**並行してよいもの**（起動・承認・NIC 構成を変えない）
- 段階 6 の I0〜I3 の追跡。保護有線端末と保護 AP 端末は送信元と試行 ID で区別できるので、同じ起動の中で並行して行える。センサーの対照確認（TCP 18080/18081）と有線・無線から監査までの再演も同じ。
- 段階 0 と 1〜3 の読み取りだけの確認、段階 4〜5a の同一性と Suricata の構成検査。
- UI・CLI・永続 audit の照合、HG-02 の権限境界の読み取り確認。
- SO-01 と HG-05 の計画（負荷の条件、記録票、室温・電源の記録の準備）。測定そのものは下の直列の枠で行う。

**順に行うもの**（他の試行と重ねない）
- 起動を伴うもの：SO-01 の連続 10 回の cold boot、HG-05 の異なる boot での採取、measured boot の負の起動、HG-08 の記録、承認済みの次回起動での復旧確認。
- 承認やリースを変えるもの：activation の承認の更新、grant の取り下げ、HG-07 の grant・withdrawal・reconnect・recovery。
- NIC や取得点を変えるもの：NIC の抜去・再接続・交換、ドックの着脱、`br0` 構成の変更。
- これらの最中は、並行の試行を止めて試行票に中断として記録する。終わったら、新しい起動・世代で並行の試行をやり直す。

## 既知の制約：ゲートウェイの取得が約 12 時間で止まる

Edge 0.2.2 では、ゲートウェイの EVE ファイルが上限の 64 MiB に達すると、ゲートウェイの取得（source）が終了し、それに続いて producer も止まった（試験機では起動から約 12 時間）。Edge 0.2.3 は、取得元が 32 MiB でファイルを自分で切り替え、統計を 30 秒ごとに書く（[Azazel-Edge#662](https://github.com/01rabbit/Azazel-Edge/pull/662)）。長時間の試行（段階 6 の追跡、HG-05 の採取など）では、取得が 12 時間を超えて続いたことと、ファイルの切り替えを試行票に記録する。取得が止まった場合は、その時刻と、その間の試行を記録する。

## 0 — 今回は対象外

試験機には Windows がなく、Debian 13 が導入済みのため、Windows を保全する Debian Live 受入は行わない。代わりに、導入済みの Debian 上で次を読み取りだけで確認し、識別子を転記せずに試行票へ記録する。

- UEFI/Secure Boot の状態、TPM 2.0 の可否（`sudo tpm2_getcap properties-fixed` から可否だけ）、実効 RAM（`grep '^MemTotal:' /proc/meminfo`）。
- `lsblk -o NAME,TYPE,SIZE,FSTYPE,MOUNTPOINTS`、`lspci -nnk`、`lsusb -t`、`iw list` で、ディスク構成、commissioning 用の暗号化領域、接続と driver、AP モードを確認する。有線 2 本の実ポートの役割と、USB Wi-Fi の AP モード・技適・帯域・チャネル・電源を確認する。
- SSD の SMART の健全性と寿命指標、満充電からの稼働時間、カバーとパッキン。

## 1〜3 — 導入済みの状態の確認

導入、preflight、commissioning はやり直さない。既存の状態を次のとおり確認して記録する。

1. **導入**：導入したコミット、`packaging/install.sh --gateway` の結果、導入した Debian パッケージの版（Suricata `1:7.0.10-1+deb13u4` を含む）を記録する。Debian の hostapd、Suricata、nftables の既定 unit が mask されたままであることを確認する。
2. **commissioning**：既存の commissioning の記録を確認し、`proposal-review --check-current-hardware` で現在の機材と照合する。不一致・曖昧なら再 commissioning が必要であり、正式試験は保留する。commissioning 用の暗号化領域が開き、所定の場所にマウントされていることを確認する。
3. **HG-01**：クリーンな導入直後の記録（導入後と grant なしの再起動後の capture）は、入れ直さないため今回は取れない。HG-01 を適用外とするか、grant を取り下げた再起動で代わりの記録を取るかは、開始判定の「未確定」のとおりオーナーが決める。

ドックの取り外し前・取り外し後・再装着後と再起動前後の `azazel-nexus status` は段階 6 の Fault で記録する。[署名手順](https://github.com/01rabbit/Azazel-Nexus/blob/ecf2ec2edd84a2ac6e373dbb05ba0e9ecbc73f89/docs/hil-runbooks/commissioning-rehearsal.md)

## 4〜5a — 測定済み起動、Edge、経路分離

1. Edge 0.2.3 amd64 は導入済みである。`/opt/azazel/edge-core` のアーカイブ、manifest、分離署名を[開始判定](cf20-internal-start.md)の値と照合し、展開したバイナリ・設定が同じバイトから来ていて root 所有であることを確認する。`/etc/azazel/edge-issuer/issuer.json` の承認 issuer、`gateway_observation_v1`、archive と component digest を確認する。
2. TPM2/Secure Boot/PCR と専用マウントを確認し、ゲートウェイ単独スコープの現在の承認（世代と期限）を確認する。期限が試行の期間に足りない、または導入し直した場合は、`az-activation generation-publish` → `request` → オフホスト署名で承認を更新する。署名済み承認の `generation_digest`、`activation_context_digest`、開始判定に固定した Nexus のコミットと Edge 0.2.3、#83 完結参照をオーナー発行の当該試行の HG-07 受領証に照合する。確認担当は受領証と別の管理された経路から現行 SHA-256 を取得し、署名済み承認を置く `az-activation install` 直前と各承認済み起動直前に再取得して照合する。失効・変更・確認不能なら停止する。導入済みなら隔離を保ち、本体コンソールで文書どおり承認を取り下げて停止し、証跡と ledger・高水位を保全する。
3. 承認済み起動では対象のみ付与され、TPM2 自動解錠・commissioning/inventory 照合が成立することを記録する。計測内容変更、TPM 欠落、専用マウント失敗、証跡破損は個別の負の起動で付与ゼロと拒否の ledger を確認する。手動復旧後は同じ boot の許可なし、承認済み次回 boot での復旧を確認する。
4. `azazel-nexus status` と systemd で gateway gate、Watcher、source、producer、intake、通常の `azazel-auditd-loop.service` を照合し、`/run/azazel-activation/granted/` の対象 marker を確認する。ゲートウェイ単独では `azazel-edge-core.service` の marker が発行されない。WAN 管理接続・未承認通過の拒否、`br0` の分離、コンソール復旧を実測する。SO-10/HG-03 の専用受動 NIC は構成に含まれないため適用外と記録する。[ゲートウェイ受入・受領証撤回](https://github.com/01rabbit/Azazel-Nexus/blob/ecf2ec2edd84a2ac6e373dbb05ba0e9ecbc73f89/docs/hil-runbooks/gateway-transit.md) · [TPM2 測定済み起動](https://github.com/01rabbit/Azazel-Nexus/blob/ecf2ec2edd84a2ac6e373dbb05ba0e9ecbc73f89/docs/commissioning-storage-at-boot.md#6-debian-13-measured-boot-for-first-light)

選定済みの Suricata は Debian `1:7.0.10-1+deb13u4`。固定 Edge は組み込みの `azazel-lite.rules` を排他的な `-S` で選び、組み込み YAML と Debian の `/etc/suricata/classification.config` を使用する。既定の Debian Suricata サービスを masked のまま保ち、`suricata-update` や外部ルールフィードを実行しない。パッケージ・承認済み ELF の同一性と、組み込みルール `46ca4c1bfe6308c891fe753eed1a40256f5a6996c59124131864a983da5ccb76`、組み込み YAML `5f7def8e32cff6568d21952b3dd96e33283133d8474cc9ebb561c47ffebd94ec` を記録する。実機で生成されたポリシー・有効な役割の設定や override の有無、実行時の引数における `-S`、分類設定、イベントの対応を保護領域で確認する。追加ルール又は override が必要ならその出所・版・ハッシュを別途審査し、承認済み候補と異なる場合は停止する。[選定 Suricata の資産照合](https://github.com/01rabbit/Azazel/blob/c6ea1279a1b2f6acfd7b935a7e067ad9c57245b6/docs/first-light-audit/evidence/gateway/cf20-suricata-source-review.md)

隔離された検証先に実行時の YAML と rule の保護コピーを置き、同じ Debian 版の実行ファイルで構成検査を行う。試験用出力ディレクトリは先に作成する。

```sh
suricata --init-errors-fatal -T -c /path/to/suricata.yaml \
  -S /path/to/azazel-lite.rules -l /path/to/test-output
```

## 6 — 実端末、UI、永続 audit、Fault と復旧

隔離網の保護有線端末と AP 端末に別々の試験 ID を割り当て、アドレス取得・内部サービス到達・承認済み上流役への通過を記録する。各端末からレビュー済みの無害な検知用通信を流し、時刻と ID ごとに I0 の実 Edge alert、I1 の incident、I2 のモデル不要の説明、I3 の CLI・UI と通常 writer の永続 audit を同じ事象として照合する。UI は導入済み製品の observer timer とループバックの `azazel-ui.socket` を運用手順に従って用意し、operator の `azazel-nexus ui-login` で本体の `http://127.0.0.1:8443/` を開く。実画面、`azazel-nexus status`、incident sequence と audit sequence の照合結果を保存し、コードやセッションを記録しない。台帳は `/var/lib/azazel/state/audit` の連鎖を文書の読み取り検証手順で確認する。audit の欠落や重複、UI 上の対応付け不能は不合格。[UI 手順](https://github.com/01rabbit/Azazel-Nexus/blob/ecf2ec2edd84a2ac6e373dbb05ba0e9ecbc73f89/docs/operator-ui.md#enabling-it-on-a-node) · [監査確認手順](https://github.com/01rabbit/Azazel-Nexus/blob/ecf2ec2edd84a2ac6e373dbb05ba0e9ecbc73f89/docs/hil-runbooks/integration-loop-rehearsal.md)

Fault は必要 NIC の抜去、短時間の再接続、別個体への交換、`br0` 構成変更を別の隔離試行にする。操作 UTC 時刻、許可撤回、Watcher/source/producer の停止と状態、旧許可で到着した新規入力の拒否、コンソール復旧を保存する。同じ起動の再接続では閉鎖を維持し、構成を戻した次の承認済み起動で同じ世代、別 boot と新しい acquisition を実測する。HG-07 は grant・withdrawal・reconnect・recovery の 4 記録と実 D-Bus 状態を要する。HMAC 化した試行証跡を署名付き bundle にまとめ、独立確認者が現行受領証ダイジェストを別経路で再取得して次を実行する。[HG-07](https://github.com/01rabbit/Azazel-Nexus/blob/ecf2ec2edd84a2ac6e373dbb05ba0e9ecbc73f89/docs/hil-runbooks/hg-07.md#accept-the-trial-for-the-nominated-first-light-candidate)

```sh
PYTHONPATH=src python3 -m tools.hil_evidence accept-gateway-trial HIL_BUNDLE \
  --operator-key EXTERNAL_PUBLIC_KEY --record HIL_BUNDLE/artifacts/gateway-record.json \
  --audit-receipt EXTERNAL_AUDIT_RECEIPT.json --current-receipt-digest OWNER_CURRENT_DIGEST
```

## 7 — 計測と引き渡し

- SO-01 は連続 10 回の cold boot を実施し、各回の解錠完了から probe 決定と監査永続化までの時間、最大値、未完了を記録する。全試行の上限は 120 秒。HG-02 は実機権限境界と各拒否の結果を保全する。HG-05 は開始判定に固定した Nexus の道具（`core-reserve-probe/6`。ゲートウェイ単独では判断と台帳を `azazel-edge-gateway.service` から測る）を使い、8 GiB class の規定負荷で異なる boot の attested run を 3 回以上採取し、各回の最大値、全体最大値、campaign 検証を記録する。SO-01/HG-05 に室温と AC／バッテリー条件を添える。ローカルモデルの admission は本試験の対象外。[SO-01](https://github.com/01rabbit/Azazel-Nexus/blob/ecf2ec2edd84a2ac6e373dbb05ba0e9ecbc73f89/docs/service-objectives.md#so-01-field-exercise--hardware-only) · [HG-02](https://github.com/01rabbit/Azazel-Nexus/blob/ecf2ec2edd84a2ac6e373dbb05ba0e9ecbc73f89/docs/hil-runbooks/hg-02.md) · [HG-05](https://github.com/01rabbit/Azazel-Nexus/blob/ecf2ec2edd84a2ac6e373dbb05ba0e9ecbc73f89/docs/core-reserve-measurement.md)
- 段階 0〜6 の first light 判定、段階 7 の個別判定、未実施項目と停止理由を記入し、実機・VM・CI は各試行 ID で追えるようにする。生データと署名済み証跡は保管先で保全し、公開用実施票には匿名参照だけを記す。実網への接続は別途オーナー判断を要する。

センサー単体の対照確認に使う通信は [試験ルールの確認結果](cf20-internal-rules.md) に従います。承認経路上の隔離した試験端末に TCP 18080 と 18081 のリスナーを用意し、保護側端末から各1回接続します。18080 で SID 9901102 が現れ、対照の 18081 でこの SID が増えないことを確認します。実際の capture が通る経路を選び、classification・reference・threshold の3設定ファイルも同じ記録に残します。

各試行の measured boot の成否・PCR 条件・復旧時の観測は、当該試行の HG-08 の記録にも残します。実機測定用の記録票にソフトウェア再演の値を転記しないでください。

### 有線・無線から監査までの再演

隔離した有線 WAN 上流役に HTTP 応答を用意し、保護有線端末と保護 AP 端末から順番に、上流役の IP を明示して `Host: gov.gateway512.invalid` と `GET /login-fixture` を1回ずつ送る。識別用の固定文字列だけを使う。上流で要求と応答を記録し、送信元端末を区別する。それぞれについて SID 9901201、取得世代、Edge の dry-run、インシデント、説明、CLI・認証済み UI・永続監査を同一試行の証跡に結び付ける。VM の仮想無線用 MAC 補正は実機手順に含めない。
