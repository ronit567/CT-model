function metrics = compute_wmh_metrics(maskVolume, voxelVolume)
%COMPUTE_WMH_METRICS Basic volumetric metrics for WMH mask.
%
% Parameters
% ----------
% maskVolume : logical|double
%   3D volume where WMH voxels are labelled as 1.
% voxelVolume : double
%   Physical volume of a voxel (mm^3).

arguments
    maskVolume {mustBeNumeric}
    voxelVolume (1,1) double {mustBePositive}
end

mask = maskVolume > 0;
conn = bwconncomp(mask, 26);
lesionVoxelCounts = cellfun(@numel, conn.PixelIdxList);

metrics = struct();
metrics.count = numel(lesionVoxelCounts);
metrics.totalVoxels = sum(lesionVoxelCounts);
metrics.voxelVolumeMM3 = voxelVolume;
metrics.totalVolumeML = metrics.totalVoxels * voxelVolume / 1000.0;
metrics.byLesion = lesionVoxelCounts;
end
