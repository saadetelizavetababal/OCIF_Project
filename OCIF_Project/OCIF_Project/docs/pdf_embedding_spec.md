# PDF Embedding Spec

- Minimal PDF constructed with a metadata field /OCIFMeta containing base64(package JSON)
- An attachment image (PNG base64) is appended in a comment block for pragmatic embedding
- This is not a full PDF spec implementation. For production, use proper /EmbeddedFiles and objects.
