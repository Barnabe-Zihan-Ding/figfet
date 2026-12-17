PYTHON ?= python3
TOOLS := skills/figfet/scripts
EXAMPLES := ns_sar adc_system comparator sar pipeline mdac sampler charge vco class_ab mixer bandgap pll quadrature amplifier filter chopper ota pair multiphase interleaved hybrid buck interlock ldo ldo_nodes link performance scope settling variation design_map losses budget imager section matching sram shifter register symbols notation

.PHONY: demo test render

demo:
	$(PYTHON) $(TOOLS)/studio.py build
	@set -e; for f in comparator amplifier ota pair sampler ldo_nodes shifter mixer bandgap; do \
		$(PYTHON) $(TOOLS)/check_wiring.py build/$$f.json; \
	done
	@set -e; for f in $(EXAMPLES); do \
		$(PYTHON) $(TOOLS)/inspect_pptx.py build/$$f.pptx --width-mm 177.8 --native --clean >/dev/null; \
	done

test:
	$(PYTHON) -m unittest discover -s tests -v

render: demo
	$(PYTHON) $(TOOLS)/render.py --check --proof-px 880 $(foreach f,$(EXAMPLES),build/$(f).pptx)
