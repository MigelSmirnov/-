# Package preview pilot

Run tools/project_packages.py INPUT OUTPUT --price-date YYYY-MM-DD offline with Python 3.12. Use a reviewed EUR seed outside this checkout, an unused output path and the actual price date. Verify that integral packages are per square metre and bathrooms per room. Only whole EUR bounds for the six supported slugs are accepted. Review output before deployment. No production database or private seed belongs on the public host.

Mount only the projected file read-only at PRESUPRO_CATALOG_DB. Restart to reload. Without this optional environment variable the two additional tools are absent. The preview is indicative, IVA unspecified, with no line items, coefficients, draft write or lead submission. No private kernel access. Smoke test list_packages and get_package with drafts:read and verify negative cases before release.

Use a separate writable volume for PRESUPRO_DRAFT_DB. The startup schema check rejects foreign tables but cannot prevent an operator from copying unrelated files. Do not mount working data directories. Expired drafts are inaccessible immediately. Every hour during continuous operation the service deletes expired rows and associated replay keys. After cleanup a reused request ID can create a new draft. This does not erase backups or guarantee physical erasure. Review retention before release.
