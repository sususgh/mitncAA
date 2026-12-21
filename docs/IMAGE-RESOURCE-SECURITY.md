# Image Resource Integrity and Malicious URL Protection

This document provides implementation guidance for the Scientific Integrity, Anti-Tampering, and Resource Security clause in MITNC-AA. It is defensive engineering guidance, not a guarantee that any application is secure.

## Threat model

Treat externally supplied image URLs, avatars, icons, SVG files, CDN redirects, metadata, and image-processing inputs as untrusted. Risks include deceptive domains, redirect abuse, parser vulnerabilities, content-type spoofing, SVG active content, server-side request forgery (SSRF), resource exhaustion, and unsafe code that mistakenly treats a resource as executable content.

A URL ending in `.net`, `.jpg`, or `.png` is not proof of trust or file type. The characters `//` in an HTTPS URL are ordinary URL syntax and do not grant privileges or execute code by themselves. Vulnerabilities arise when applications parse, concatenate, fetch, decode, or execute untrusted input unsafely.

## Required defensive controls

1. **Parse, do not concatenate.** Use a standards-compliant URL parser. Allow only explicitly supported schemes (normally HTTPS); reject user-info tricks, malformed hosts, unexpected ports, control characters, and ambiguous encodings.
2. **Constrain destinations.** Prefer an allowlist of approved image hosts or a controlled image proxy. Resolve DNS and validate every redirect hop. Block loopback, private, link-local, multicast, reserved, and cloud metadata destinations for IPv4 and IPv6. Re-check the final connected address to reduce DNS-rebinding risk.
3. **Verify actual content.** Enforce response-size and time limits. Do not trust the extension or Content-Type header alone. Check file signatures and successfully decode with a maintained image library. Reject mismatches and malformed files.
4. **Treat images as inert data.** Never pass an image URL or image bytes to a shell, script interpreter, dynamic loader, HTML execution sink, or installer. Use parameterized APIs; do not build shell commands from URLs.
5. **Handle SVG as active content.** Prefer rasterizing untrusted SVG to PNG/WebP in a sandbox. If SVG must be supported, sanitize it with a maintained allowlist sanitizer and serve it from an isolated origin without application credentials.
6. **Isolate parsers.** Run image decoders, thumbnail generators, and format converters with least privilege, no unnecessary network access, memory/CPU/time limits, and a read-only or disposable filesystem.
7. **Protect the browser.** Apply a restrictive Content Security Policy (CSP), avoid inline SVG from untrusted sources, set safe response headers, and use a separate media origin where practical.
8. **Maintain provenance.** Keep an asset manifest with source URL, retrieval time, detected media type, cryptographic hash, review status, and license/provenance information. Sign release manifests and verify them before publishing.
9. **Fail closed and recover safely.** Quarantine suspicious assets, reject them from release builds, log enough evidence for investigation, and provide a safe replacement path. Do not execute, retaliate against, or destroy anything on the remote host.

## Build and review checks

- Scan source for remote image references and unexpected schemes.
- Flag newly introduced domains and redirect destinations for review.
- Test malformed URLs, redirect chains, oversized files, MIME/signature mismatches, SVG scripts/external references, and SSRF attempts against local/private IPv4 and IPv6 ranges.
- Pin dependencies and keep image libraries patched.
- Include security tests in CI; require review for changes to asset-loading code.

## Limits

These controls reduce risk but do not prove an asset or host is harmless. A valid image can still exploit a decoder vulnerability; keep decoders patched and isolated. A license clause states conditions and reserves rights; the application must implement the technical controls. Obtain jurisdiction-specific legal review before relying on any contractual remedy.
