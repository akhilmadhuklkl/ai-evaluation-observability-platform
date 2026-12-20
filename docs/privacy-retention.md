# Privacy and retention

The platform keeps privacy controls explicit and local-first. Trace export applies recursive redaction before data is sent to optional observability vendors. API authentication can be enabled with `AI_PLATFORM_API_KEY`. The default `AI_PLATFORM_RETENTION_DAYS=0` disables automatic deletion so local development data is not unexpectedly removed.

When retention is enabled, call the SQLite store's `purge_runs_older_than(retention_days=...)` operation from a scheduled maintenance job. The operation deletes old evaluation runs and their associated human feedback together. Values below one are rejected, preventing an accidental purge-all operation. Retention should be selected according to the sensitivity of the evaluated data and the project's privacy requirements.
