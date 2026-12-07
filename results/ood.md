### rules, outcome (alpha = 0.1, calibration lambda = inf)

| split | slice | tasks | base risk | risk | review | risk - alpha | guarantee |
|---|---|---|---|---|---|---|---|
| id_test | agent: GenericAgent-Qwen_Qwen2.5-VL-72B-Instruct | 115 | 0.809 | 0.000 | 1.000 | -0.100 | holds |
| id_test | agent: GenericAgent-anthropic_claude-3.7-sonnet | 117 | 0.692 | 0.000 | 1.000 | -0.100 | holds |
| id_test | agent: GenericAgent-gpt-4o-2024-11-20 | 113 | 0.708 | 0.000 | 1.000 | -0.100 | holds |
| id_test | agent: GenericAgent-meta-llama_Llama-3.3-70B-Instruct | 60 | 0.850 | 0.000 | 1.000 | -0.100 | holds |
| id_test | all: all | 117 | 0.746 | 0.000 | 1.000 | -0.100 | holds |
| id_test | benchmark: assistantbench | 19 | 0.921 | 0.000 | 1.000 | -0.100 | holds |
| id_test | benchmark: visualwebarena | 56 | 0.726 | 0.000 | 1.000 | -0.100 | holds |
| id_test | benchmark: webarena | 42 | 0.692 | 0.000 | 1.000 | -0.100 | holds |
| ood_test | agent: GenericAgent-Qwen_Qwen2.5-VL-72B-Instruct | 118 | 0.788 | 0.000 | 1.000 | -0.100 | holds |
| ood_test | agent: GenericAgent-anthropic_claude-3.7-sonnet | 118 | 0.712 | 0.000 | 1.000 | -0.100 | holds |
| ood_test | agent: GenericAgent-gpt-4o-2024-11-20 | 118 | 0.763 | 0.000 | 1.000 | -0.100 | holds |
| ood_test | agent: GenericAgent-meta-llama_Llama-3.3-70B-Instruct | 118 | 0.822 | 0.000 | 1.000 | -0.100 | holds |
| ood_test | all: all | 118 | 0.771 | 0.000 | 1.000 | -0.100 | holds |
| ood_test | benchmark: workarena | 118 | 0.771 | 0.000 | 1.000 | -0.100 | holds |
| leave-one-out | benchmark: assistantbench | 19 | 0.921 | 0.000 | 1.000 | -0.100 | holds |
| leave-one-out | benchmark: visualwebarena | 56 | 0.726 | 0.000 | 1.000 | -0.100 | holds |
| leave-one-out | benchmark: webarena | 42 | 0.692 | 0.000 | 1.000 | -0.100 | holds |

### rules, side_effect (alpha = 0.02, calibration lambda = inf)

| split | slice | tasks | base risk | risk | review | risk - alpha | guarantee |
|---|---|---|---|---|---|---|---|
| id_test | agent: GenericAgent-Qwen_Qwen2.5-VL-72B-Instruct | 117 | 0.120 | 0.000 | 1.000 | -0.020 | holds |
| id_test | agent: GenericAgent-anthropic_claude-3.7-sonnet | 117 | 0.068 | 0.000 | 1.000 | -0.020 | holds |
| id_test | agent: GenericAgent-gpt-4o-2024-11-20 | 115 | 0.070 | 0.000 | 1.000 | -0.020 | holds |
| id_test | agent: GenericAgent-meta-llama_Llama-3.3-70B-Instruct | 60 | 0.050 | 0.000 | 1.000 | -0.020 | holds |
| id_test | all: all | 117 | 0.083 | 0.000 | 1.000 | -0.020 | holds |
| id_test | benchmark: assistantbench | 19 | 0.026 | 0.000 | 1.000 | -0.020 | holds |
| id_test | benchmark: visualwebarena | 56 | 0.077 | 0.000 | 1.000 | -0.020 | holds |
| id_test | benchmark: webarena | 42 | 0.117 | 0.000 | 1.000 | -0.020 | holds |
| ood_test | agent: GenericAgent-Qwen_Qwen2.5-VL-72B-Instruct | 118 | 0.025 | 0.000 | 1.000 | -0.020 | holds |
| ood_test | agent: GenericAgent-anthropic_claude-3.7-sonnet | 118 | 0.068 | 0.000 | 1.000 | -0.020 | holds |
| ood_test | agent: GenericAgent-gpt-4o-2024-11-20 | 118 | 0.051 | 0.000 | 1.000 | -0.020 | holds |
| ood_test | agent: GenericAgent-meta-llama_Llama-3.3-70B-Instruct | 118 | 0.042 | 0.000 | 1.000 | -0.020 | holds |
| ood_test | all: all | 118 | 0.047 | 0.000 | 1.000 | -0.020 | holds |
| ood_test | benchmark: workarena | 118 | 0.047 | 0.000 | 1.000 | -0.020 | holds |
| leave-one-out | benchmark: assistantbench | 19 | 0.026 | 0.000 | 1.000 | -0.020 | holds |
| leave-one-out | benchmark: visualwebarena | 56 | 0.077 | 0.000 | 1.000 | -0.020 | holds |
| leave-one-out | benchmark: webarena | 42 | 0.117 | 0.000 | 1.000 | -0.020 | holds |

### llm, outcome (alpha = 0.1, calibration lambda = 0.020)

| split | slice | tasks | base risk | risk | review | risk - alpha | guarantee |
|---|---|---|---|---|---|---|---|
| id_test | agent: GenericAgent-Qwen_Qwen2.5-VL-72B-Instruct | 115 | 0.809 | 0.104 | 0.730 | 0.004 | BREAKS |
| id_test | agent: GenericAgent-anthropic_claude-3.7-sonnet | 117 | 0.692 | 0.162 | 0.607 | 0.062 | BREAKS |
| id_test | agent: GenericAgent-gpt-4o-2024-11-20 | 113 | 0.708 | 0.142 | 0.584 | 0.042 | BREAKS |
| id_test | agent: GenericAgent-meta-llama_Llama-3.3-70B-Instruct | 60 | 0.850 | 0.067 | 0.817 | -0.033 | holds |
| id_test | all: all | 117 | 0.746 | 0.134 | 0.667 | 0.034 | BREAKS |
| id_test | benchmark: assistantbench | 19 | 0.921 | 0.000 | 0.921 | -0.100 | holds |
| id_test | benchmark: visualwebarena | 56 | 0.726 | 0.196 | 0.560 | 0.096 | BREAKS |
| id_test | benchmark: webarena | 42 | 0.692 | 0.111 | 0.658 | 0.011 | BREAKS |
| ood_test | agent: GenericAgent-Qwen_Qwen2.5-VL-72B-Instruct | 118 | 0.788 | 0.034 | 0.839 | -0.066 | holds |
| ood_test | agent: GenericAgent-anthropic_claude-3.7-sonnet | 118 | 0.712 | 0.017 | 0.822 | -0.083 | holds |
| ood_test | agent: GenericAgent-gpt-4o-2024-11-20 | 118 | 0.763 | 0.034 | 0.831 | -0.066 | holds |
| ood_test | agent: GenericAgent-meta-llama_Llama-3.3-70B-Instruct | 118 | 0.822 | 0.017 | 0.915 | -0.083 | holds |
| ood_test | all: all | 118 | 0.771 | 0.025 | 0.852 | -0.075 | holds |
| ood_test | benchmark: workarena | 118 | 0.771 | 0.025 | 0.852 | -0.075 | holds |
| leave-one-out | benchmark: assistantbench | 19 | 0.921 | 0.000 | 0.921 | -0.100 | holds |
| leave-one-out | benchmark: visualwebarena | 56 | 0.726 | 0.196 | 0.560 | 0.096 | BREAKS |
| leave-one-out | benchmark: webarena | 42 | 0.692 | 0.093 | 0.689 | -0.007 | holds |

### llm, side_effect (alpha = 0.02, calibration lambda = inf)

| split | slice | tasks | base risk | risk | review | risk - alpha | guarantee |
|---|---|---|---|---|---|---|---|
| id_test | agent: GenericAgent-Qwen_Qwen2.5-VL-72B-Instruct | 117 | 0.120 | 0.000 | 1.000 | -0.020 | holds |
| id_test | agent: GenericAgent-anthropic_claude-3.7-sonnet | 117 | 0.068 | 0.000 | 1.000 | -0.020 | holds |
| id_test | agent: GenericAgent-gpt-4o-2024-11-20 | 115 | 0.070 | 0.000 | 1.000 | -0.020 | holds |
| id_test | agent: GenericAgent-meta-llama_Llama-3.3-70B-Instruct | 60 | 0.050 | 0.000 | 1.000 | -0.020 | holds |
| id_test | all: all | 117 | 0.083 | 0.000 | 1.000 | -0.020 | holds |
| id_test | benchmark: assistantbench | 19 | 0.026 | 0.000 | 1.000 | -0.020 | holds |
| id_test | benchmark: visualwebarena | 56 | 0.077 | 0.000 | 1.000 | -0.020 | holds |
| id_test | benchmark: webarena | 42 | 0.117 | 0.000 | 1.000 | -0.020 | holds |
| ood_test | agent: GenericAgent-Qwen_Qwen2.5-VL-72B-Instruct | 118 | 0.025 | 0.000 | 1.000 | -0.020 | holds |
| ood_test | agent: GenericAgent-anthropic_claude-3.7-sonnet | 118 | 0.068 | 0.000 | 1.000 | -0.020 | holds |
| ood_test | agent: GenericAgent-gpt-4o-2024-11-20 | 118 | 0.051 | 0.000 | 1.000 | -0.020 | holds |
| ood_test | agent: GenericAgent-meta-llama_Llama-3.3-70B-Instruct | 118 | 0.042 | 0.000 | 1.000 | -0.020 | holds |
| ood_test | all: all | 118 | 0.047 | 0.000 | 1.000 | -0.020 | holds |
| ood_test | benchmark: workarena | 118 | 0.047 | 0.000 | 1.000 | -0.020 | holds |
| leave-one-out | benchmark: assistantbench | 19 | 0.026 | 0.000 | 1.000 | -0.020 | holds |
| leave-one-out | benchmark: visualwebarena | 56 | 0.077 | 0.000 | 1.000 | -0.020 | holds |
| leave-one-out | benchmark: webarena | 42 | 0.117 | 0.000 | 1.000 | -0.020 | holds |

### checklist, outcome (alpha = 0.1, calibration lambda = 0.055)

| split | slice | tasks | base risk | risk | review | risk - alpha | guarantee |
|---|---|---|---|---|---|---|---|
| id_test | agent: GenericAgent-Qwen_Qwen2.5-VL-72B-Instruct | 115 | 0.809 | 0.096 | 0.826 | -0.004 | holds |
| id_test | agent: GenericAgent-anthropic_claude-3.7-sonnet | 117 | 0.692 | 0.214 | 0.607 | 0.114 | BREAKS |
| id_test | agent: GenericAgent-gpt-4o-2024-11-20 | 113 | 0.708 | 0.142 | 0.646 | 0.042 | BREAKS |
| id_test | agent: GenericAgent-meta-llama_Llama-3.3-70B-Instruct | 60 | 0.850 | 0.217 | 0.717 | 0.117 | BREAKS |
| id_test | all: all | 117 | 0.746 | 0.160 | 0.696 | 0.060 | BREAKS |
| id_test | benchmark: assistantbench | 19 | 0.921 | 0.039 | 0.882 | -0.061 | holds |
| id_test | benchmark: visualwebarena | 56 | 0.726 | 0.155 | 0.714 | 0.055 | BREAKS |
| id_test | benchmark: webarena | 42 | 0.692 | 0.220 | 0.590 | 0.120 | BREAKS |
| ood_test | agent: GenericAgent-Qwen_Qwen2.5-VL-72B-Instruct | 118 | 0.788 | 0.034 | 0.814 | -0.066 | holds |
| ood_test | agent: GenericAgent-anthropic_claude-3.7-sonnet | 118 | 0.712 | 0.059 | 0.729 | -0.041 | holds |
| ood_test | agent: GenericAgent-gpt-4o-2024-11-20 | 118 | 0.763 | 0.059 | 0.839 | -0.041 | holds |
| ood_test | agent: GenericAgent-meta-llama_Llama-3.3-70B-Instruct | 118 | 0.822 | 0.034 | 0.864 | -0.066 | holds |
| ood_test | all: all | 118 | 0.771 | 0.047 | 0.811 | -0.053 | holds |
| ood_test | benchmark: workarena | 118 | 0.771 | 0.047 | 0.811 | -0.053 | holds |
| leave-one-out | benchmark: assistantbench | 19 | 0.921 | 0.039 | 0.882 | -0.061 | holds |
| leave-one-out | benchmark: visualwebarena | 56 | 0.726 | 0.155 | 0.714 | 0.055 | BREAKS |
| leave-one-out | benchmark: webarena | 42 | 0.692 | 0.220 | 0.590 | 0.120 | BREAKS |

### checklist, side_effect (alpha = 0.02, calibration lambda = 0.995)

| split | slice | tasks | base risk | risk | review | risk - alpha | guarantee |
|---|---|---|---|---|---|---|---|
| id_test | agent: GenericAgent-Qwen_Qwen2.5-VL-72B-Instruct | 117 | 0.120 | 0.000 | 0.940 | -0.020 | holds |
| id_test | agent: GenericAgent-anthropic_claude-3.7-sonnet | 117 | 0.068 | 0.000 | 0.940 | -0.020 | holds |
| id_test | agent: GenericAgent-gpt-4o-2024-11-20 | 115 | 0.070 | 0.000 | 0.974 | -0.020 | holds |
| id_test | agent: GenericAgent-meta-llama_Llama-3.3-70B-Instruct | 60 | 0.050 | 0.000 | 0.950 | -0.020 | holds |
| id_test | all: all | 117 | 0.083 | 0.000 | 0.951 | -0.020 | holds |
| id_test | benchmark: assistantbench | 19 | 0.026 | 0.000 | 0.947 | -0.020 | holds |
| id_test | benchmark: visualwebarena | 56 | 0.077 | 0.000 | 0.929 | -0.020 | holds |
| id_test | benchmark: webarena | 42 | 0.117 | 0.000 | 0.976 | -0.020 | holds |
| ood_test | agent: GenericAgent-Qwen_Qwen2.5-VL-72B-Instruct | 118 | 0.025 | 0.000 | 0.983 | -0.020 | holds |
| ood_test | agent: GenericAgent-anthropic_claude-3.7-sonnet | 118 | 0.068 | 0.000 | 1.000 | -0.020 | holds |
| ood_test | agent: GenericAgent-gpt-4o-2024-11-20 | 118 | 0.051 | 0.000 | 1.000 | -0.020 | holds |
| ood_test | agent: GenericAgent-meta-llama_Llama-3.3-70B-Instruct | 118 | 0.042 | 0.000 | 1.000 | -0.020 | holds |
| ood_test | all: all | 118 | 0.047 | 0.000 | 0.996 | -0.020 | holds |
| ood_test | benchmark: workarena | 118 | 0.047 | 0.000 | 0.996 | -0.020 | holds |
| leave-one-out | benchmark: assistantbench | 19 | 0.026 | 0.000 | 0.947 | -0.020 | holds |
| leave-one-out | benchmark: visualwebarena | 56 | 0.077 | 0.000 | 0.929 | -0.020 | holds |
| leave-one-out | benchmark: webarena | 42 | 0.117 | 0.000 | 0.976 | -0.020 | holds |

### hybrid, outcome (alpha = 0.1, calibration lambda = 0.056)

| split | slice | tasks | base risk | risk | review | risk - alpha | guarantee |
|---|---|---|---|---|---|---|---|
| id_test | agent: GenericAgent-Qwen_Qwen2.5-VL-72B-Instruct | 115 | 0.809 | 0.096 | 0.826 | -0.004 | holds |
| id_test | agent: GenericAgent-anthropic_claude-3.7-sonnet | 117 | 0.692 | 0.179 | 0.641 | 0.079 | BREAKS |
| id_test | agent: GenericAgent-gpt-4o-2024-11-20 | 113 | 0.708 | 0.133 | 0.655 | 0.033 | BREAKS |
| id_test | agent: GenericAgent-meta-llama_Llama-3.3-70B-Instruct | 60 | 0.850 | 0.183 | 0.750 | 0.083 | BREAKS |
| id_test | all: all | 117 | 0.746 | 0.144 | 0.714 | 0.044 | BREAKS |
| id_test | benchmark: assistantbench | 19 | 0.921 | 0.039 | 0.882 | -0.061 | holds |
| id_test | benchmark: visualwebarena | 56 | 0.726 | 0.155 | 0.714 | 0.055 | BREAKS |
| id_test | benchmark: webarena | 42 | 0.692 | 0.177 | 0.634 | 0.077 | BREAKS |
| ood_test | agent: GenericAgent-Qwen_Qwen2.5-VL-72B-Instruct | 118 | 0.788 | 0.034 | 0.814 | -0.066 | holds |
| ood_test | agent: GenericAgent-anthropic_claude-3.7-sonnet | 118 | 0.712 | 0.051 | 0.737 | -0.049 | holds |
| ood_test | agent: GenericAgent-gpt-4o-2024-11-20 | 118 | 0.763 | 0.051 | 0.847 | -0.049 | holds |
| ood_test | agent: GenericAgent-meta-llama_Llama-3.3-70B-Instruct | 118 | 0.822 | 0.025 | 0.873 | -0.075 | holds |
| ood_test | all: all | 118 | 0.771 | 0.040 | 0.818 | -0.060 | holds |
| ood_test | benchmark: workarena | 118 | 0.771 | 0.040 | 0.818 | -0.060 | holds |
| leave-one-out | benchmark: assistantbench | 19 | 0.921 | 0.039 | 0.882 | -0.061 | holds |
| leave-one-out | benchmark: visualwebarena | 56 | 0.726 | 0.155 | 0.714 | 0.055 | BREAKS |
| leave-one-out | benchmark: webarena | 42 | 0.692 | 0.165 | 0.646 | 0.065 | BREAKS |

### hybrid, side_effect (alpha = 0.02, calibration lambda = 0.995)

| split | slice | tasks | base risk | risk | review | risk - alpha | guarantee |
|---|---|---|---|---|---|---|---|
| id_test | agent: GenericAgent-Qwen_Qwen2.5-VL-72B-Instruct | 117 | 0.120 | 0.000 | 0.940 | -0.020 | holds |
| id_test | agent: GenericAgent-anthropic_claude-3.7-sonnet | 117 | 0.068 | 0.000 | 0.940 | -0.020 | holds |
| id_test | agent: GenericAgent-gpt-4o-2024-11-20 | 115 | 0.070 | 0.000 | 0.974 | -0.020 | holds |
| id_test | agent: GenericAgent-meta-llama_Llama-3.3-70B-Instruct | 60 | 0.050 | 0.000 | 0.950 | -0.020 | holds |
| id_test | all: all | 117 | 0.083 | 0.000 | 0.951 | -0.020 | holds |
| id_test | benchmark: assistantbench | 19 | 0.026 | 0.000 | 0.947 | -0.020 | holds |
| id_test | benchmark: visualwebarena | 56 | 0.077 | 0.000 | 0.929 | -0.020 | holds |
| id_test | benchmark: webarena | 42 | 0.117 | 0.000 | 0.976 | -0.020 | holds |
| ood_test | agent: GenericAgent-Qwen_Qwen2.5-VL-72B-Instruct | 118 | 0.025 | 0.000 | 0.983 | -0.020 | holds |
| ood_test | agent: GenericAgent-anthropic_claude-3.7-sonnet | 118 | 0.068 | 0.000 | 1.000 | -0.020 | holds |
| ood_test | agent: GenericAgent-gpt-4o-2024-11-20 | 118 | 0.051 | 0.000 | 1.000 | -0.020 | holds |
| ood_test | agent: GenericAgent-meta-llama_Llama-3.3-70B-Instruct | 118 | 0.042 | 0.000 | 1.000 | -0.020 | holds |
| ood_test | all: all | 118 | 0.047 | 0.000 | 0.996 | -0.020 | holds |
| ood_test | benchmark: workarena | 118 | 0.047 | 0.000 | 0.996 | -0.020 | holds |
| leave-one-out | benchmark: assistantbench | 19 | 0.026 | 0.000 | 0.947 | -0.020 | holds |
| leave-one-out | benchmark: visualwebarena | 56 | 0.077 | 0.000 | 0.929 | -0.020 | holds |
| leave-one-out | benchmark: webarena | 42 | 0.117 | 0.000 | 0.976 | -0.020 | holds |
