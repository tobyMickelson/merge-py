#!/usr/bin/env python3

import statistics


class MergeError(ValueError):
    pass


def merge(files: list[bytes]) -> bytes:
    if len(files) < 1:
        raise MergeError("No input files provided")
    
    corrupted_data = []
    recovered_data = bytearray()

    for copy_name in files:
        with open(copy_name, "rb") as copy:
            corrupted_data.append(copy.read())
    if any([len(corrupted_data[0]) != len(copy) for copy in corrupted_data]):
        raise MergeError(f"Not all files are the same size")

    if all([hash(corrupted_data[0]) == hash(copy) for copy in corrupted_data]):
        return corrupted_data[0]

    for index in range(len(corrupted_data[0])):
        mode = statistics.multimode([copy[index] for copy in corrupted_data])
        if len(mode) != 1:
            raise MergeError(f"Not enough data to recover, multiple most common bytes {tuple(mode)} at byte {index} (0x{index:X})")
        else:
            recovered_data.append(mode[0])

    return bytes(recovered_data)


if __name__ == "__main__":
    try:
        import os, sys

        if len(sys.argv) <= 1:
            print(
                    f"usage: {sys.argv[0]} [file ...]\n"
                    f"       where files are in numbered subdirectories\n"
                    f"\n"
                    f"used to merge together and rescue multiple\n"
                    f"bit-rotted or corrupted-on-read files\n"
                    f"\n"
                    f"see readme for more information on setup"
            )

        quiet = os.environ.get("MERGE_QUIET")
        quiet = int(quiet) if quiet else 0
        QUIET_SKIPS = 0x0001
        QUIET_STATUS = 0b0010
        QUIET_ERRORS = 0b0100

        num_files = len(sys.argv[1:])
        for file_num in range(1, len(sys.argv[1:]) + 1):
            file = sys.argv[file_num].split('/', 1)[1]
            merge_files = [
                f"{directory}/{file}" for directory in os.listdir()
                if os.path.isdir(directory) and directory.isdigit() and os.path.isfile(f"{directory}/{file}")
            ]

            if len(merge_files) < 1:
                if not quiet & QUIET_SKIPS:
                    print(f"file {file} does not exist")
                continue

            if os.path.isfile(f"recovered/{file}.skip"):
                if not quiet & QUIET_SKIPS:
                    print(f"skipping (presumedly) erroneous file {file} ({file_num}/{num_files})")
                continue

            if os.path.isfile(f"recovered/{file}") and os.path.getsize(f"recovered/{file}") == os.path.getsize(merge_files[0]):
                if not quiet & QUIET_SKIPS:
                    print(f"skipping (presumedly) already recovered file {file} ({file_num}/{num_files})")
                continue
        
            if not quiet & QUIET_STATUS:
                print(f"merging {file} ({len(merge_files)} {"file" if len(merge_files) == 1 else "files"}) ({file_num}/{num_files})")

            try:
                recovered_data = merge(merge_files)
            except MergeError as e:
                if not quiet & QUIET_ERRORS:
                    print(e)
                with open(f"recovered/{file}.skip", "w") as skipfile:
                    skipfile.write(f"{e}\n")
                continue

            with open(f"recovered/{file}", "wb") as recovered:
                recovered.write(recovered_data)

    except KeyboardInterrupt:
        print()
        exit(1)
