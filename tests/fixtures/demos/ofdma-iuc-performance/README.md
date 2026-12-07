# OFDMA IUC Performance demo

1. Open **Upstream → IUC Performance → Select inputs…**.
2. Drag `setup.json` and `rxmer-baseline.bin` from this folder into the dialog.
   Include `pre-eq-a-current.bin` to use the optional current Pre-EQ.
3. Select IUC 12 (256-QAM), IUC 13 (16-QAM), or both. Choose **Continue**,
   then **Start**. Open **IUC Performance Results** to compare the selected IUCs.

These synthetic inputs use the same 95 MHz grid. The CMTS probe has mean
RxMER 36 dB and standard deviation 0.75 dB. The current Pre-EQ is unity.
The two manifests in `provenance/` identify the source fixtures and hashes.
