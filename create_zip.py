import shutil
import os

OUTPUT_FILENAME = 'Zepto_vs_Blinkit_PowerBI_Ready'
FORMAT = 'zip'
DIR_TO_ZIP = 'PowerBI_Datasets'

# Copy the guide into the folder before zipping so it's self-contained
try:
    shutil.copy('PowerBI_Guide.md', f'{DIR_TO_ZIP}/READ_ME_FIRST_Guide.md')
except:
    pass

shutil.make_archive(OUTPUT_FILENAME, FORMAT, DIR_TO_ZIP)
print(f"Created {OUTPUT_FILENAME}.{FORMAT}")
