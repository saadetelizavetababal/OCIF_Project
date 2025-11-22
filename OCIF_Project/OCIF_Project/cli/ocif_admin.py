# cli/ocif_admin.py
import argparse
from branches.branch_manager import generate_branch_keys

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--outdir', default='branches/branch_keys')
    p.add_argument('--bits', type=int, default=1024)
    args = p.parse_args()
    generate_branch_keys(args.outdir, args.bits)
    print("Generated branch keys in", args.outdir)

if __name__ == '__main__':
    main()
