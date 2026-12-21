.PHONY: pdf figures
pdf:
	pdflatex -halt-on-error -interaction=nonstopmode -recorder main.tex
	bibtex main
	pdflatex -halt-on-error -interaction=nonstopmode -recorder main.tex
	pdflatex -halt-on-error -interaction=nonstopmode -recorder main.tex
	pdflatex -halt-on-error -interaction=nonstopmode -recorder main.tex

figures:
	python3 analysis.py $(INDEX)
