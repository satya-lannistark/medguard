# Limitations

This is a research-only independent portfolio project. It is not a medical device, not clinically validated, and not suitable for care decisions. Do not supply patient data. Local operation is not proof of GDPR compliance.

The 140 structured synthetic fixtures test extraction, evidence-ID selection, missing or conflicting records, and a small set of prompt injections; they cannot establish clinical knowledge, semantic entailment, general hallucination rates, out-of-distribution performance, medical safety or regulatory readiness. Difficulty labels are hand-assigned by category, not calibrated psychometric estimates. Identical template families and repeated observations are not statistically independent. Exact-answer and unsupported-answer checks compare only with fixture labels. The deterministic baseline is deliberately tailored to the fixture syntax; results are not a fair comparison of general language capability.

Ollama model availability, runtime compatibility, digest, quantization and performance depend on the machine. The repository includes the historical five-case Qwen runs and one actual 420-observation v0.3.0 Lenovo comparison, along with a 42-observation subset preview. Automated tests mock inference; the preview and full runs are measured. MedGemma weights and validation results are not included. Text-only evaluation does not test multimodal capability.

Warm-up is excluded from scoring; later requests may still reload due to runtime pressure. Verified unloading covers model residency, not filesystem cache state. Other workloads, drivers, power settings and quantization can affect timings. Do not claim causality from one run. Never copy generated responses into clinical records.

The optional runtime VRAM snapshot is point-in-time model residency, not measured peak GPU memory, energy or utilization.
