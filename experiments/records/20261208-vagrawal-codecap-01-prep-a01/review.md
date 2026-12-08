# Preparation executed; scheduler wrapper failed after artifact-upload timeout

All3 recorder stages passed (smoke admission, code/math capacity, exact controlSFT768 packing). Slurm FAILED/1:0 because dashboard.log_artifact raised AuthenticationError with underlying W&B SDK service busy/timeout after the recorder finished. W&B online run/summary were synced; verified scratch archive and compact home export succeeded. Preparation itself is usable and was fully reverified before scheduler recovery. No candidate policy trained in this preparation.

Compact index anchor and all existing indexed compact files SHA256/size checked
locally. Native source/recipe identities and sealed archive receipt/full-copy
checksum flag rechecked on Kuma. Scratch remains temporary, not backup.
Independent scientific review pending. See scheduler recovery receipt for
cancelled submissions and first model execution under replacement Slurm IDs.
