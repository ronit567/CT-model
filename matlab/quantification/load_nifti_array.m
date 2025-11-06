function array = load_nifti_array(pathStr)
%LOAD_NIFTI_ARRAY Read a NIfTI file into a numeric array, handling .nii.gz.

arguments
    pathStr (1,:) char
end

niiPath = strip_gz(pathStr);
array = niftiread(niiPath);
end
