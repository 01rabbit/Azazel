# Diagram provenance

These three diagrams were drawn for the Azazel umbrella documentation from its
existing doctrine text. The SVG files are their editable originals. They use
simple geometry and the browser's generic sans-serif font. The repository's
[Apache-2.0 license](../licenses/azazel-apache-2.0.txt) applies to these new illustrations.

| Source | Doctrine |
| --- | --- |
| [Gateway boundary](gateway-boundary.svg) | [Cyber Scapegoat Gateway](../../philosophy/cyber-scapegoat-gateway.md) |
| [Delaying action cycle](delaying-action-cycle.svg) | [Delaying Action](../../philosophy/delaying-action.md) |
| [Initiative through response](initiative-through-response.svg) | [Go no Sen](../../philosophy/go-no-sen.md) |

The earlier three illustrations and two prototype photographs are retired from
forward umbrella distributions. The [historical asset review](https://github.com/01rabbit/Azazel/blob/ecc93a1/docs/first-light-audit/evidence/platforms/pages-and-asset-origins/README.md)
retains their identities and unresolved origins. Historical tags and predecessor
trees remain archived. The existing umbrella logo and banner still require a
separate branding decision.

The source-export check verifies the exact SVGs and rejects the five retired
files by SHA-256, including copies moved to other paths. Run from the repository
root:

```sh
git archive HEAD | python3 -B dev/check-platform-illustrations.py
```

Use `python3 -B dev/check-platform-illustrations.py --pages < artifact.tar` to
check a nominated Pages output.
