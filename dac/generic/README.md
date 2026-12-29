# Other parallel DAC

Selection: `idf.py menuconfig` -> "parlioSDR DAC" -> "Other parallel DAC (set the properties below)", then set
resolution, code format and clock edge. Wire the data right-aligned to SD0..SD(n-1) and the clock to DAC_CLK.
For a DAC in permanent use, create a folder of its own (see [docs/DAC_HAL.md](../../docs/DAC_HAL.md)).
