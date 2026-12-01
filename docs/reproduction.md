# ACL 2025 Token Prepending 期中复现

目标：复现 Table 1 中 LLaMA2-7B 的 PromptEOL 与 PromptEOL + TP，并补充同层对照
数据：STS12、STS13、STS14、STS15、STS16、STSBenchmark、SICKRelatedness
指标：七项 Spearman × 100 及其算术平均

A：Vanilla，最后一层
B：TP，第 27 层，starting_index=1，exiting_index=7
C：Vanilla，第 27 层

设备：AutoDL 单张 Tesla V100-PCIE-32GB
计划精度：FP16。运行后记录实际参数精度、设备和结果