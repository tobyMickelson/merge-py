# MERGE.PY

## Usage

```sh
./merge.py [file ...]
```

Files should be in numbered subdirectories.

The `./` before `merge.py` may be omotted if the program is in the `PATH`
environment variable.

## Example

Each of the numbered subdirectories is a copy of the files where each file is
(presumedly) corrupted at different locations.

Please note that a minimum of three copies is needed. With only one copy, each
file just passes through and with two copies, it either passes through or can
only detect errors.

Example file tree before running commands:

```
.
├── 1
│   ├── bar
│   └── foo
├── 2
│   ├── bar
│   └── foo
├── 3
│   ├── bar
│   └── foo
└── merge.py
```

There are multiple ways the command can be run.

Globbing (the `*`) can be used to rescue all files:

```sh
./merge.py 1/*
```

Alternatively, singular or multiple files can be passed:

```sh
./merge.py 2/foo 2/bar
```

```sh
./merge.py 3/bar
```

Example file tree after running commands:

```
.
├── 1
│   ├── bar
│   └── foo
├── 2
│   ├── bar
│   └── foo
├── 3
│   ├── bar
│   └── foo
├── merge.py
└── recovered
    ├── bar.skip
    └── foo
```

A `.skip` file is created indicating that a file errored, and is to be skipped
if rerun. The file contains the error message which is also printed to the
screen.

## Verbosity

The verbosity of the program can be controled by setting bitflags in the
`MERGE_QUIET` environment variable. To silence skipped files, this catagory
includes files skips because they do not exist, set `MERGE_QUIET=1`. Status
update, the per-file ones, and errors can be silenced via setting
`MERGE_QUIET=2` and `MERGE_QUIET=4` respectively.
