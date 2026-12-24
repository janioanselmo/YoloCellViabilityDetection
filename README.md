# YOLOv8 Cell Viability Detection

![Python](https://img.shields.io/badge/python-v3.11+-blue.svg)
![PyTorch](https://img.shields.io/badge/PyTorch-v2.6+-red.svg)
![YOLOv8](https://img.shields.io/badge/YOLOv8-Ultralytics-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## 🇧🇷 PT-BR

Detecção e classificação automatizada de células de *Saccharomyces cerevisiae* com e sem coloração por azul de metileno usando deep learning com YOLOv8.

### Visão Geral

Este projeto foi desenvolvido como Trabalho de Conclusão de Curso em Engenharia Eletrônica na UFSC em 2025. O objetivo é automatizar a análise de viabilidade celular tradicionalmente feita de forma manual, reduzindo subjetividade e aumentando produtividade.

### Resultados Principais

**Ainda não há resultado de desempenho publicado.** Os valores que constavam aqui e no notebook (mAP, F1 e métricas por classe) foram retirados em 24/12/2026: eram digitados, divergiam entre si, não havia saída salva que os comprovasse e o conjunto de teste nunca era avaliado pelo código. Também foi retirada a conclusão de que a augmentação mínima é a melhor, porque os treinos comparados diferiam em vários fatores ao mesmo tempo.

O notebook agora calcula tudo o que mostra. Os números voltam a esta página depois do novo treino, com data, sementes e saída salva:

- **Comparação:** referência + 4 estratégias, cada uma mudando um só fator, com 3 sementes cada.
- **Escolha:** estratégia e limiar definidos só com a validação.
- **Teste:** medido uma vez, no fim, com o gabarito completo (sem o filtro de qualidade, que vale só para o treino).

### Tecnologias

- YOLOv8 / Ultralytics.
- PyTorch.
- Python 3.11.
- Ambiente Kaggle com GPU Tesla P100.
- Dataset com 329 imagens e 4.930 anotações celulares (informado pelo autor; o Bloco 1 imprime a contagem).

### Estrutura

| Arquivo | Descrição |
| --- | --- |
| `tcc_yolo_cell_detection.ipynb` | Notebook principal com preparação, treinamento, avaliação e inferência |
| `tests/` | Teste do notebook com dados sintéticos, sem treinar |
| `requirements.txt` | Dependências Python |
| `AUDIT.md` | Auditoria técnica com riscos e melhorias |
| `LICENSE` | Licença MIT |

### Como Executar

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

No Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Execute o notebook `tcc_yolo_cell_detection.ipynb` sequencialmente. Fora do Kaggle, indique antes as pastas:

- `YOLO_CELL_DATA_ROOT`: dataset original, com `train/`, `valid/` e `test/`, cada uma com `_annotations.coco.json` e as imagens.
- `YOLO_CELL_WORK_ROOT`: onde gravar o dataset convertido, os treinos e a pasta `resultados/`.

O Bloco 5 faz 15 treinos (5 configurações x 3 sementes) e precisa de GPU. Se a sessão cair, rode de novo com a mesma `YOLO_CELL_WORK_ROOT`: os treinos concluídos são reaproveitados. No Kaggle, a pasta de saída precisa ser mantida entre as sessões.

Para conferir só se há imagens repetidas entre treino, validação e teste, bastam as três primeiras células (sem GPU).

Teste do código: `python -m pip install pytest` e `python -m pytest tests`.

### Arquitetura do Notebook

- Setup: ambiente, dependências e imports.
- Bloco 1: análise exploratória do dataset COCO.
- Bloco 1B: conferência de repetição entre treino, validação e teste.
- Bloco 2: preparação de dados e conversão COCO para YOLO.
- Bloco 3: treinamento baseline YOLOv8.
- Bloco 4: visualização e análise de detecções.
- Bloco 5: comparação das estratégias, um fator por vez, na validação.
- Bloco 6: escolha da estratégia e do limiar, na validação.
- Bloco 7: avaliação final no teste.
- Bloco 8: gráficos dos resultados medidos.
- Bloco 9: repetibilidade da inferência.
- Bloco 10: variação entre sementes da configuração escolhida.
- Bloco 11: sistema de análise unificado.

### Sistema de Inferência

```python
results = universal_analysis("path/to/image.jpg")  # usa o limiar escolhido no Bloco 6
results = universal_analysis("path/to/folder/", conf_threshold=0.55)
results = universal_analysis("path/", conf_threshold=0.6, max_visualize=10)
```

### Limitações

- Escopo específico para *S. cerevisiae* com azul de metileno.
- Dataset pequeno no conjunto de teste.
- A divisão treino/validação/teste veio pronta e ainda não foi conferida contra repetição (Bloco 1B); recortes da mesma foto e campos vizinhos da mesma lâmina não são detectados pela conferência.
- Modalidade única: microscopia brightfield.

### Trabalhos Futuros

- Validar com datasets maiores.
- Estender para outras espécies celulares.
- Testar diferentes técnicas de coloração.
- Criar interface laboratorial.
- Comparar com outras arquiteturas.
- Exportar o bloco de inferência para módulo Python independente.

### Auditoria Técnica

Consulte [`AUDIT.md`](AUDIT.md) para bugs priorizados, melhorias de manutenção e oportunidades de contribuição.

### Citação

```bibtex
@misc{tcc2025celldetection,
  title={Sistema Automatizado para Detecção e Classificação de Viabilidade Celular em Saccharomyces cerevisiae Utilizando YOLOv8},
  author={[João Henrique Anizelli Godoi]},
  year={2025},
  school={Universidade Federal de Santa Catarina},
  type={Trabalho de Conclusão de Curso},
  url={https://github.com/joaohanizelli/yolo-cell-viability-detection}
}
```

### Licença

MIT License. Consulte `LICENSE`.

---

## 🇺🇸 English

Automated detection and classification of *Saccharomyces cerevisiae* cells with and without methylene blue staining using YOLOv8 deep learning.

### Overview

This project was developed as a Bachelor's Thesis in Electronic Engineering at UFSC in 2025. The goal is to automate cell viability analysis traditionally performed manually, reducing subjectivity and increasing throughput.

### Key Results

**No performance result is published yet.** The figures previously shown here and in the notebook (mAP, F1 and per-class metrics) were withdrawn on 24/12/2026 (DD/MM/YYYY): they were typed in, disagreed with each other, had no saved output to support them, and the code never evaluated the test set. The conclusion that minimal augmentation works best was also withdrawn, because the compared runs differed in several factors at once.

The notebook now computes everything it shows. Numbers will return to this page after the new training, with date, seeds and saved output:

- **Comparison:** baseline + 4 strategies, each changing a single factor, with 3 seeds each.
- **Selection:** strategy and threshold chosen on validation only.
- **Test:** measured once, at the end, against the complete ground truth (without the quality filter, which applies to training only).

### Technologies

- YOLOv8 / Ultralytics.
- PyTorch.
- Python 3.11.
- Kaggle environment with Tesla P100 GPU.
- Dataset with 329 images and 4,930 cellular annotations (as reported by the author; Block 1 prints the count).

### Structure

| File | Description |
| --- | --- |
| `tcc_yolo_cell_detection.ipynb` | Main notebook with preparation, training, evaluation and inference |
| `tests/` | Notebook test with synthetic data, no training |
| `requirements.txt` | Python dependencies |
| `AUDIT.md` | Technical audit with risks and improvements |
| `LICENSE` | MIT license |

### How to Run

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Run `tcc_yolo_cell_detection.ipynb` sequentially. Outside Kaggle, set the folders first:

- `YOLO_CELL_DATA_ROOT`: original dataset, with `train/`, `valid/` and `test/`, each holding `_annotations.coco.json` and the images.
- `YOLO_CELL_WORK_ROOT`: where the converted dataset, the training runs and the `resultados/` folder are written.

Block 5 runs 15 trainings (5 configurations x 3 seeds) and needs a GPU. If the session drops, run it again with the same `YOLO_CELL_WORK_ROOT`: finished trainings are reused. On Kaggle, the output folder must be kept between sessions.

To only check for repeated images across train, validation and test, the first three cells are enough (no GPU).

Code test: `python -m pip install pytest` and `python -m pytest tests`.

### Notebook Architecture

- Setup: environment, dependencies and imports.
- Block 1: COCO dataset exploratory analysis.
- Block 1B: check for repeated images across train, validation and test.
- Block 2: data preparation and COCO to YOLO conversion.
- Block 3: YOLOv8 baseline training.
- Block 4: detection visualization and analysis.
- Block 5: strategy comparison, one factor at a time, on validation.
- Block 6: strategy and threshold selection, on validation.
- Block 7: final evaluation on the test set.
- Block 8: plots of the measured results.
- Block 9: inference repeatability.
- Block 10: seed-to-seed variation of the selected configuration.
- Block 11: unified analysis system.

### Inference System

```python
results = universal_analysis("path/to/image.jpg")  # uses the threshold selected in Block 6
results = universal_analysis("path/to/folder/", conf_threshold=0.55)
results = universal_analysis("path/", conf_threshold=0.6, max_visualize=10)
```

### Limitations

- Specific scope for *S. cerevisiae* with methylene blue.
- Small test dataset.
- The train/validation/test split came ready-made and has not been checked for repetition yet (Block 1B); crops of the same photo and neighbouring fields of the same slide are not detected by the check.
- Single modality: brightfield microscopy.

### Future Work

- Validate on larger datasets.
- Extend to other cell species.
- Test different staining techniques.
- Create a laboratory GUI.
- Compare with other architectures.
- Export inference block to a standalone Python module.

### Technical Audit

See [`AUDIT.md`](AUDIT.md) for prioritized bugs, maintainability improvements and contribution opportunities.

### Citation

```bibtex
@misc{tcc2025celldetection,
  title={Sistema Automatizado para Detecção e Classificação de Viabilidade Celular em Saccharomyces cerevisiae Utilizando YOLOv8},
  author={[João Henrique Anizelli Godoi]},
  year={2025},
  school={Universidade Federal de Santa Catarina},
  type={Trabalho de Conclusão de Curso},
  url={https://github.com/joaohanizelli/yolo-cell-viability-detection}
}
```

### License

MIT License. See `LICENSE`.

### Auditoria / Audit
#### PT-BR
- Prioridade maxima: reproducibilidade do ambiente, versoes e dados de entrada.
- Limpar artefatos gerados e separar claramente fonte, experimento e saida.
- Documentar como executar o fluxo do zero e como validar resultados.
- Se houver notebook, garantir ordem de execucao e saida consistente.
#### EN
- Top priority: reproducibility of the environment, versions and input data.
- Clean generated artifacts and separate source, experiment and output clearly.
- Document how to run the flow from scratch and how to validate results.
- If a notebook exists, keep execution order and outputs consistent.

