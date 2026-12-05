# Panasonic TOUGHBOOK CF-20 First Light 実機手順

対象は CF-20（CF-20E0193VJ）の 8 GiB pilot、Debian 13 amd64 / CPython 3.13、ゲートウェイ単独構成。段階 0〜7 はインターネット・社内網から隔離した試験区画で実施する。今回の WAN は有線で隔離した上流役につなぎ、保護有線と保護 AP だけを `br0` に収容する。管理復旧には本体コンソールを使う。試験開始前に実施票へ試行 ID、UTC 時刻、担当・確認者、期待結果、停止条件と保管先を記入する。想定外の結果で停止し、是正後は新しい試行 ID でやり直す。製造番号、恒久 MAC、TPM 識別子、資産番号、鍵、Wi-Fi 資格情報は共有票に記さず、必要な生の証跡はアクセス制限された HIL 保管先に置く。[計画 #478](https://github.com/01rabbit/Azazel-Nexus/issues/478) · [構成 #511](https://github.com/01rabbit/Azazel-Nexus/issues/511) · [実施票](https://github.com/01rabbit/Azazel-Nexus/blob/a4f2249726a81d4ca9ab5e38e418c1b95748c026/docs/first-light-worksheet.md)

## 開始の判定と資材

- 正式な段階 0 の前に、選定済み Debian 13 amd64 Wi-Fi の CF-20 内部試用に適用される #83 のオーナー判断・完結参照を、正確な候補の監査範囲、残存条件、通知・ソース等の義務の扱い、必須チェック、機能の採否・実装・回帰に照合する。#511 の構成承認と独立再演、既存の実機作業承認も試行票に添える。シリーズ全体や公開再配布の判定は該当する監査記録で確認する。未記入、不一致、確認不能なら正式試験は保留し、対象の実機項目は未実施と記録する。[監査 #83](https://github.com/01rabbit/Azazel/issues/83) · [開始ゲート](https://github.com/01rabbit/Azazel-Nexus/blob/a4f2249726a81d4ca9ab5e38e418c1b95748c026/docs/first-light-preparation.md)
- オーナー指定は `debian-wifi-amd64`。候補明細 `nomination.json` の SHA-256 は `b696df90abb5a92ac7960d97a580ef09efded135a88ae31c67ab190ac5fafb48`。Nexus は `a4f2249726a81d4ca9ab5e38e418c1b95748c026`、Edge は `01bd24e6a64287efe76e2fe10723243efd422e65`。配布媒体で以下の照合を行い、Debian Live ISO は別途、承認済み画像に対して Debian の署名済みチェックサムを検証する。候補明細と、段階 4 で試行ごとに発行される HG-07 受領証をそれぞれ記録する。[候補指定](https://github.com/01rabbit/Azazel-Nexus/pull/519#pullrequestreview-6201858137)

```sh
# nomination.json と files/ を含む候補ディレクトリから
sha256sum -c <<'SUMS'
b696df90abb5a92ac7960d97a580ef09efded135a88ae31c67ab190ac5fafb48  nomination.json
750609bea877031f05edc7f91bdff6200f5c95bccd248ce26188ad14dcf6b65b  files/gateway-prereqs-debian13-amd64-wifi.tar
2f305e8a8dbe4678b891c40c43c652a4fe3199acb5e9452ea4e365429d4cb43b  files/debian-wifi-amd64-recipient.json
8c965735eceb1631a9097af9bd8344e05a8e338e3347b46ef961cd5b52be00eb  files/azazel-edge-core-0.2.0-x86_64.release.tar.gz
59659ad4666ec9604cc186554d10b84ff655d55f58203f8609fefd65b76a280e  files/nexus-a4f2249-qa-signed-edge.tar.gz
SUMS
```

初回受領時と転送後・使用前に、配布 verifier を実行する。専用の配布ディレクトリ `DELIVERY_DIR` には上記 4 個の通常ファイルだけを置く。候補明細 `OWNER_NOMINATION` と ISO は外に置く。確認担当は `TRUSTED_NOMINATION_SHA256` をオーナーの独立した経路から取得する。承認された Edge 発行元の信頼設定を、独立した管理手順で `/etc/azazel/edge-issuer/issuer.json` に root 所有・グループ／その他書き込み不可で配備し、失効・floor を確認してから実行する。

```sh
# exact clean reviewed Nexus checkout
git rev-parse HEAD
git status --porcelain
# HEAD が a4f2249726a81d4ca9ab5e38e418c1b95748c026 と一致し、
# git status の出力が空であることを確認してから実行
python3 -B tools/verify_cf20_delivery.py \
  "$DELIVERY_DIR" "$OWNER_NOMINATION" "$TRUSTED_NOMINATION_SHA256"
```

終了 0 と `CF-20 scope and companion checks passed` を記録する。終了 2 の拒否やその他の失敗、候補・信頼設定の不一致では停止し、導入へ進まない。使用メディアの byte 照合、Nexus wheel、Edge の署名と通知、Debian 資材の照合結果を保存し、正式な実機開始判定も別途記録する。[配布 verifier 手順](https://github.com/01rabbit/Azazel-Nexus/blob/a4f2249726a81d4ca9ab5e38e418c1b95748c026/docs/hil-runbooks/offline-install.md)

## 事前確認 — 読み取り専用のポート確認

オーナーが許可した場合、正式開始前に Windows 11 上でのポート外観確認、または下記の非破壊 Live 起動で OS が認識するポート・driver・bus を読み取りだけで確認できる。「事前確認」の試行参照で管理し、段階 0 の実測は開始条件の成立後に記録する。AMT 変更、導入、TPM 再設定、commissioning、ネットワークの稼働は正式な承認手順に従う。

準備環境には Git、Python 3.13 の venv、ACL ツールが必要です。Debian Live の署名済み媒体と選定済みプールのどちらから得たか、導入した版とともに記録します。不足時は出典を確認できる媒体を用意してから続行します。

## 0 — Windows 11 を保全する Debian Live 受入

Windows を正常終了する。AC と本体コンソールを確保し、検証済み Debian Live USB を一時ブートメニューから選び、**Live** で起動する。内蔵 Windows ボリュームへの自動マウントを避け、インストーラー、パーティション編集、フォーマット、書き込みマウント、TPM クリアは実行しない。BitLocker の復旧手段とファームウェア設定の復元手順を状態変更前にオーナーと確認する。MEBx での AMT 無効化等は既存の承認と復旧準備を確認してから別操作として行う。Live を終了したら USB を抜き、Windows へ戻れることを確認してから結果を記録する。

- BIOS 版、UEFI/Secure Boot、TPM 2.0 と VT-d、AMT/MEBx 設定、ME と共用する NIC を確認する。TPM は `sudo tpm2_getcap properties-fixed` の結果から 2.0 の可否だけを転記する。Live にコマンドがなければ検査未完として扱う。
- `grep '^MemTotal:' /proc/meminfo`、`lsblk -o NAME,TYPE,SIZE,FSTYPE,TRAN,MOUNTPOINTS`、`lspci -nnk`、`lsusb -t`、`iw list` で実効 RAM、接続と driver、AP モードを確認する。有線 2 本の実ポートをドック着脱と照合し、USB Wi-Fi の AP モード、技適、帯域・チャネル、電源を確認する。SSD は SMART の健全性と寿命指標を読み取り、試行票に識別子を転記しない。満充電からの稼働時間、カバーとパッキンも記録する。
- 有線不足、役割の重複・曖昧さ、必要無線の未認識は保留し、オーナーに構成を確認する。TPM 不可は段階 4 に進まない。段階 1〜3 はそれぞれの開始条件に従い、TPM をカーネルが認識せず preflight が `A-8` で拒否したら段階 2 で止める。[計画 §4–5](https://github.com/01rabbit/Azazel-Nexus/blob/a4f2249726a81d4ca9ab5e38e418c1b95748c026/docs/first-light.md)

## 1〜3 — 導入、preflight、commissioning

1. HG-01 は承認済みのクリーンな永続 Debian 13 amd64 対象で行う。Windows 保全の試行では段階 0 の Live と導入先を区別し、Windows 内蔵 SSD に書かず、オーナーが指定した独立媒体と起動経路を照合する。対象・復旧・承認が未確定ならここで停止する。LUKS2 と commissioning 用の専用暗号化マウント、`nftables`、必要な Debian パッケージを用意する。導入前から独立 capture を開始し、有線・無線観測の範囲とドロップを記録する。
2. `gateway-prereqs-debian13-amd64-wifi.tar` の署名済み Debian `InRelease` と索引・パッケージを照合し、同梱のローカル APT ソースだけを使う。導入前に Debian の hostapd、Suricata、nftables の既定 unit を文書どおり永続 mask する。候補メディアの名称と実機の WAN 方式を実施票に記録する。[オフライン前提](https://github.com/01rabbit/Azazel-Nexus/blob/a4f2249726a81d4ca9ab5e38e418c1b95748c026/docs/hil-runbooks/offline-install.md)
レビュー済みローカル APT の例。隔離側の Debian 本体で root として実行し、`MEDIA` は検証済み媒体のパスへ置き換える。APT のシミュレーション結果を確認してから実導入へ進む。

```sh
systemctl mask hostapd.service hostapd@.service suricata.service nftables.service
install -d -m 0755 /opt/azn-gateway-debian /var/lib/apt/azazel-gateway-lists
tar --no-same-owner -xf MEDIA/files/gateway-prereqs-debian13-amd64-wifi.tar \
  -C /opt/azn-gateway-debian
cat >/etc/apt/azazel-gateway.list <<'APT'
deb [arch=amd64 signed-by=/usr/share/keyrings/debian-archive-keyring.pgp] file:/opt/azn-gateway-debian/repo trixie main
APT
apt_gateway() {
    apt-get -o Dir::Etc::sourcelist=/etc/apt/azazel-gateway.list \
        -o Dir::Etc::sourceparts=- \
        -o Dir::State::lists=/var/lib/apt/azazel-gateway-lists \
        -o Acquire::Languages=none "$@"
}
apt_gateway update
apt_gateway -s --no-install-recommends install dnsmasq-base hostapd iproute2 iw nftables suricata procps python3-venv acl
apt_gateway --no-install-recommends install dnsmasq-base hostapd iproute2 iw nftables suricata procps python3-venv acl
```

VM と同じ選定パッケージを導入する場合、既定の supplicant unit を以下のとおり mask する。今回の WAN は有線のままとする。

```sh
systemctl mask wpa_supplicant.service wpa_supplicant@.service \
  wpa_supplicant-nl80211@.service wpa_supplicant-wired@.service
apt_gateway -s --no-install-recommends install wpasupplicant
apt_gateway --no-install-recommends install wpasupplicant
```

### Nexus の導入と先に通すゲート

独立したレビュー済み Nexus checkout の verifier で導入する。大文字は実際の管理パスに置き換える。

```sh
sudo install -d -m 0755 /var/lib/azazel-offline /opt/azazel-nexus
sudo python3 -I CHECKOUT/tools/offline_bundle.py install \
  --bundle MEDIA/files/nexus-a4f2249-qa-signed-edge.tar.gz \
  --into /var/lib/azazel-offline/bundle --venv /opt/azazel-nexus/venv \
  --python /usr/bin/python3 --run-installer --installer-option=--gateway
```

導入と preflight の間に、`az-hil-capture hg-01` で導入後と grant なしの再起動後を記録する。activation controller の所定例外を除き operational unit が masked / inactive であり、外部 capture に operational 通信がないことを確認する。次に隔離 LAN・AP と本体コンソール、LUKS 保存先・保護キーを整え、preflight の `HIL_PREFLIGHT_READY` を得てから commissioning へ進む。`HIL_PREFLIGHT_BLOCKED` は不足コードを記録して停止する。

HG-01 が合格し隔離トポロジが準備できた時点で preflight を実行する。READY を確認してから次の行を実行する。

```sh
/opt/azazel-nexus/venv/bin/azazel-nexus hil-preflight --gateway
# HIL_PREFLIGHT_READY を確認してから別操作として実行
/opt/azazel-nexus/venv/bin/azazel-nexus commission --gateway
```

`az-hil-capture hg-04` で恒久アドレスの取得可否を保護領域に記録し、WAN・保護有線・保護 AP と `br0` 取得点・管理復旧を operator が明示して署名する。未使用 NIC は `unassigned`。Nexus の `proposal-export`、署名、`proposal-review --check-current-hardware` で照合する。ドックの取り外し前・取り外し後・再装着後と再起動前後の `azazel-nexus status` を保存する。喪失時は `COMMISSIONING_REQUIRED`、再装着だけでは同じ boot に許可が戻らない。識別の不一致・曖昧は再 commissioning を要する。誤付与、同じ boot での再許可、手動 unmask が必要な場合は停止する。[署名手順](https://github.com/01rabbit/Azazel-Nexus/blob/a4f2249726a81d4ca9ab5e38e418c1b95748c026/docs/hil-runbooks/commissioning-rehearsal.md)

## 4〜5a — 測定済み起動、Edge、経路分離

1. 世代発行前に Edge 0.2.0 amd64 のアーカイブ、manifest、分離署名を検証し、アーカイブと同じバイトから展開したバイナリ・設定を root 所有の `/opt/azazel/edge-core` に配置する。承認 issuer の公開情報を `/etc/azazel/edge-issuer/issuer.json` に配備し、`gateway_observation_v1`、archive と component digest を確認する。
2. TPM2/Secure Boot/PCR と専用マウントを確認し、ゲートウェイ単独スコープで `az-activation generation-publish` → `request` → オフホスト署名へ進む。署名済み承認の `generation_digest`、`activation_context_digest`、Nexus/Edge 配布候補、#83 完結参照をオーナー発行の当該試行の HG-07 受領証に照合する。確認担当は受領証と別の管理された経路から現行 SHA-256 を取得し、署名済み承認を置く `az-activation install` 直前と各承認済み起動直前に再取得して照合する。失効・変更・確認不能なら停止する。導入済みなら隔離を保ち、本体コンソールで文書どおり承認を取り下げて停止し、証跡と ledger・高水位を保全する。
3. 承認済み起動では対象のみ付与され、TPM2 自動解錠・commissioning/inventory 照合が成立することを記録する。計測内容変更、TPM 欠落、専用マウント失敗、証跡破損は個別の負の起動で付与ゼロと拒否の ledger を確認する。手動復旧後は同じ boot の許可なし、承認済み次回 boot での復旧を確認する。
4. `azazel-nexus status` と systemd で gateway gate、Watcher、source、producer、intake、通常の `azazel-auditd-loop.service` を照合し、`/run/azazel-activation/granted/` の対象 marker を確認する。ゲートウェイ単独では `azazel-edge-core.service` の marker が発行されない。WAN 管理接続・未承認通過の拒否、`br0` の分離、コンソール復旧を実測する。SO-10/HG-03 の専用受動 NIC は構成に含まれないため適用外と記録する。[ゲートウェイ受入・受領証撤回](https://github.com/01rabbit/Azazel-Nexus/blob/a4f2249726a81d4ca9ab5e38e418c1b95748c026/docs/hil-runbooks/gateway-transit.md) · [TPM2 測定済み起動](https://github.com/01rabbit/Azazel-Nexus/blob/a4f2249726a81d4ca9ab5e38e418c1b95748c026/docs/commissioning-storage-at-boot.md#6-debian-13-measured-boot-for-first-light)

選定済みの Suricata は Debian `1:7.0.10-1+deb13u4`。固定 Edge は組み込みの `azazel-lite.rules` を排他的な `-S` で選び、組み込み YAML と Debian の `/etc/suricata/classification.config` を使用する。既定の Debian Suricata サービスを masked のまま保ち、`suricata-update` や外部ルールフィードを実行しない。パッケージ・承認済み ELF の同一性と、組み込みルール `46ca4c1bfe6308c891fe753eed1a40256f5a6996c59124131864a983da5ccb76`、組み込み YAML `5f7def8e32cff6568d21952b3dd96e33283133d8474cc9ebb561c47ffebd94ec` を記録する。実機で生成されたポリシー・有効な役割の設定や override の有無、実行時の引数における `-S`、分類設定、イベントの対応を保護領域で確認する。追加ルール又は override が必要ならその出所・版・ハッシュを別途審査し、承認済み候補と異なる場合は停止する。[選定 Suricata の資産照合](https://github.com/01rabbit/Azazel/blob/c6ea1279a1b2f6acfd7b935a7e067ad9c57245b6/docs/first-light-audit/evidence/gateway/cf20-suricata-source-review.md)

隔離された検証先に実行時の YAML と rule の保護コピーを置き、同じ Debian 版の実行ファイルで構成検査を行う。試験用出力ディレクトリは先に作成する。

```sh
suricata --init-errors-fatal -T -c /path/to/suricata.yaml \
  -S /path/to/azazel-lite.rules -l /path/to/test-output
```

## 6 — 実端末、UI、永続 audit、Fault と復旧

隔離網の保護有線端末と AP 端末に別々の試験 ID を割り当て、アドレス取得・内部サービス到達・承認済み上流役への通過を記録する。各端末からレビュー済みの無害な検知用通信を流し、時刻と ID ごとに I0 の実 Edge alert、I1 の incident、I2 のモデル不要の説明、I3 の CLI・UI と通常 writer の永続 audit を同じ事象として照合する。UI は導入済み製品の observer timer とループバックの `azazel-ui.socket` を運用手順に従って用意し、operator の `azazel-nexus ui-login` で本体の `http://127.0.0.1:8443/` を開く。実画面、`azazel-nexus status`、incident sequence と audit sequence の照合結果を保存し、コードやセッションを記録しない。台帳は `/var/lib/azazel/state/audit` の連鎖を文書の読み取り検証手順で確認する。audit の欠落や重複、UI 上の対応付け不能は不合格。[UI 手順](https://github.com/01rabbit/Azazel-Nexus/blob/a4f2249726a81d4ca9ab5e38e418c1b95748c026/docs/operator-ui.md#enabling-it-on-a-node) · [監査確認手順](https://github.com/01rabbit/Azazel-Nexus/blob/a4f2249726a81d4ca9ab5e38e418c1b95748c026/docs/hil-runbooks/integration-loop-rehearsal.md)

Fault は必要 NIC の抜去、短時間の再接続、別個体への交換、`br0` 構成変更を別の隔離試行にする。操作 UTC 時刻、許可撤回、Watcher/source/producer の停止と状態、旧許可で到着した新規入力の拒否、コンソール復旧を保存する。同じ起動の再接続では閉鎖を維持し、構成を戻した次の承認済み起動で同じ世代、別 boot と新しい acquisition を実測する。HG-07 は grant・withdrawal・reconnect・recovery の 4 記録と実 D-Bus 状態を要する。HMAC 化した試行証跡を署名付き bundle にまとめ、独立確認者が現行受領証ダイジェストを別経路で再取得して次を実行する。[HG-07](https://github.com/01rabbit/Azazel-Nexus/blob/a4f2249726a81d4ca9ab5e38e418c1b95748c026/docs/hil-runbooks/hg-07.md#accept-the-trial-for-the-nominated-first-light-candidate)

```sh
PYTHONPATH=src python3 -m tools.hil_evidence accept-gateway-trial HIL_BUNDLE \
  --operator-key EXTERNAL_PUBLIC_KEY --record HIL_BUNDLE/artifacts/gateway-record.json \
  --audit-receipt EXTERNAL_AUDIT_RECEIPT.json --current-receipt-digest OWNER_CURRENT_DIGEST
```

## 7 — 計測と引き渡し

- SO-01 は連続 10 回の cold boot を実施し、各回の解錠完了から probe 決定と監査永続化までの時間、最大値、未完了を記録する。全試行の上限は 120 秒。HG-02 は実機権限境界と各拒否の結果を保全する。HG-05 は 8 GiB class の規定負荷で異なる boot の attested run を 3 回以上採取し、各回の最大値、全体最大値、campaign 検証を記録する。SO-01/HG-05 に室温と AC／バッテリー条件を添える。ローカルモデルの admission は本試験の対象外。[SO-01](https://github.com/01rabbit/Azazel-Nexus/blob/a4f2249726a81d4ca9ab5e38e418c1b95748c026/docs/service-objectives.md#so-01-field-exercise--hardware-only) · [HG-02](https://github.com/01rabbit/Azazel-Nexus/blob/a4f2249726a81d4ca9ab5e38e418c1b95748c026/docs/hil-runbooks/hg-02.md) · [HG-05](https://github.com/01rabbit/Azazel-Nexus/blob/a4f2249726a81d4ca9ab5e38e418c1b95748c026/docs/core-reserve-measurement.md)
- 段階 0〜6 の first light 判定、段階 7 の個別判定、未実施項目と停止理由を記入し、実機・VM・CI は各試行 ID で追えるようにする。生データと署名済み証跡は保管先で保全し、公開用実施票には匿名参照だけを記す。実網への接続は別途オーナー判断を要する。

センサー単体の対照確認に使う通信は [試験ルールの確認結果](cf20-internal-rules.md) に従います。承認経路上の隔離した試験端末に TCP 18080 と 18081 のリスナーを用意し、保護側端末から各1回接続します。18080 で SID 9901102 が現れ、対照の 18081 でこの SID が増えないことを確認します。実際の capture が通る経路を選び、classification・reference・threshold の3設定ファイルも同じ記録に残します。

各試行の measured boot の成否・PCR 条件・復旧時の観測は、当該試行の HG-08 の記録にも残します。実機測定用の記録票にソフトウェア再演の値を転記しないでください。

### 有線・無線から監査までの再演

隔離した有線 WAN 上流役に HTTP 応答を用意し、保護有線端末と保護 AP 端末から順番に、上流役の IP を明示して `Host: gov.gateway512.invalid` と `GET /login-fixture` を1回ずつ送る。識別用の固定文字列だけを使う。上流で要求と応答を記録し、送信元端末を区別する。それぞれについて SID 9901201、取得世代、Edge の dry-run、インシデント、説明、CLI・認証済み UI・永続監査を同一試行の証跡に結び付ける。VM の仮想無線用 MAC 補正は実機手順に含めない。
