function outPath = strip_gz(pathStr)
%STRIP_GZ Ensure a .nii(.gz) file is accessible on disk.
%   If the file is gzipped it is decompressed into a temporary folder.

arguments
    pathStr (1,:) char
end

if endsWith(pathStr, '.nii')
    outPath = pathStr;
    return
elseif endsWith(pathStr, '.nii.gz')
    cacheDir = tempdir;
    [~, name] = fileparts(pathStr(1:end-3));
    outPath = fullfile(cacheDir, strcat(name, '.nii'));
    if ~isfile(outPath)
        gunzip(pathStr, cacheDir);
    end
else
    error('Unsupported file format: %s', pathStr);
end
end
