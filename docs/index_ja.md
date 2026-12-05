---
title: Azazel（日本語）
nav_exclude: true
---

<div class="az-hero">
  <p class="az-lang"><a href="{{ site.baseurl }}/">English</a> | <a href="{{ site.baseurl }}/index_ja">日本語</a></p>
  <p class="az-kicker">Cyber Scapegoat Gateway</p>
  <h1>思想を先に、制御を常に。</h1>
  <p class="az-lead">Azazelは命名規則 <code>Azazel-&lt;Form&gt; &lt;Role&gt;</code> を採用し、決定論的なローカル判断を軸に、サイバー空間で遅滞行動を実装します。</p>
  <img src="{{ site.baseurl }}/assets/branding/azazel-series-banner.svg" alt="Azazel System Banner" />
  <p class="az-badges">
    <a href="https://github.com/01rabbit/Azazel-Edge/releases"><img alt="Azazel-Edge release" src="https://img.shields.io/github/v/release/01rabbit/Azazel-Edge?display_name=tag&label=Azazel-Edge&color=00c2d7"></a>
    <a href="https://github.com/01rabbit/Azazel-Gadget/releases"><img alt="Azazel-Gadget release" src="https://img.shields.io/github/v/release/01rabbit/Azazel-Gadget?display_name=tag&label=Azazel-Gadget&color=00c2d7"></a>
    <a href="https://github.com/01rabbit/Azazel-Knowledge/actions"><img alt="Azazel-Knowledge CI" src="https://img.shields.io/github/actions/workflow/status/01rabbit/Azazel-Knowledge/test.yml?label=Azazel-Knowledge%20CI"></a>
    <a href="https://github.com/01rabbit/Azazel-Fabric/releases"><img alt="Azazel-Fabric release" src="https://img.shields.io/github/v/release/01rabbit/Azazel-Fabric?display_name=tag&label=Azazel-Fabric&color=00c2d7"></a>
  </p>
</div>

<div class="az-grid">
  <section class="az-card">
    <h2>中核メッセージ</h2>
    <p>攻撃を単に遮断しない。拘束し、遅らせ、観測し、時間を稼ぐ。</p>
  </section>
  <section class="az-card">
    <h2>リポジトリの役割</h2>
    <ul>
      <li><code>01rabbit/Azazel</code>: 思想、命名、アーキテクチャの母艦</li>
      <li><code>01rabbit/Azazel-Edge</code>: フィールド向けエッジSOC/NOC実装</li>
      <li><code>01rabbit/Azazel-Gadget</code>: 可搬型の個人向け戦術防御実装</li>
      <li><code>01rabbit/Azazel-Knowledge</code>(AZ-04、旧称 Azazel-CTI): 助言専用の戦術CTIノード「Azazel-Knowledge Advisor」。Edgeに命令はしない</li>
      <li><code>01rabbit/Azazel-Fabric</code>(AZ-05、旧称 Azazel-Common): シリーズ共有の契約ライブラリ「Azazel-Fabric Contract」</li>
      <li><code>01rabbit/Azazel-Boot</code>(AZ-03): 民間災害対応向けUSB SSD起動環境「Azazel-Boot Responder」</li>
      <li><code>01rabbit/Azazel-Nexus</code>(AZ-07): 堅牢型Linux PC向け常設統合ノード「Azazel-Nexus Gateway」</li>
    </ul>
  </section>
  <section class="az-card">
    <h2>まず読む場所</h2>
    <ul>
      <li><a href="{{ site.baseurl }}/philosophy/README">Philosophy Index</a></li>
      <li><a href="{{ site.baseurl }}/concepts/system-overview">System Overview</a></li>
      <li><a href="{{ site.baseurl }}/products/README">Products Index</a></li>
      <li><a href="{{ site.baseurl }}/specs/naming">Naming Convention</a></li>
      <li><a href="{{ site.baseurl }}/specs/comparative-benefit-v1">防御上の実益を測る比較評価</a></li>
    </ul>
  </section>
  <section class="az-card">
    <h2>実装リポジトリ</h2>
    <ul>
      <li><a href="https://github.com/01rabbit/Azazel-Edge">Azazel-Edge</a></li>
      <li><a href="https://github.com/01rabbit/Azazel-Gadget">Azazel-Gadget</a></li>
      <li><a href="https://github.com/01rabbit/Azazel-Knowledge">Azazel-Knowledge Advisor(AZ-04、旧称 Azazel-CTI)</a></li>
      <li><a href="https://github.com/01rabbit/Azazel-Fabric">Azazel-Fabric Contract(AZ-05、共有契約、旧称 Azazel-Common)</a></li>
      <li><a href="https://github.com/01rabbit/Azazel-Boot">Azazel-Boot Responder(AZ-03、民間災害対応USB SSD)</a></li>
      <li><a href="https://github.com/01rabbit/Azazel-Nexus">Azazel-Nexus Gateway(AZ-07、堅牢型統合ノード)</a></li>
    </ul>
  </section>
  <section class="az-card">
    <h2>ライセンス</h2>
    <ul>
      <li><code>Azazel</code>: Apache-2.0</li>
      <li><code>Azazel-Edge</code>: MIT</li>
      <li><code>Azazel-Gadget</code>: MIT</li>
      <li><code>Azazel-Knowledge</code>: MIT</li>
      <li><code>Azazel-Fabric</code>: MIT</li>
    </ul>
  </section>
</div>
