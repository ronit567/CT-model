function metrics = compute_pvs_metrics(maskVolume, voxelVolume)
%COMPUTE_PVS_METRICS Basic volumetric metrics for PVS detections.

arguments
    maskVolume {mustBeNumeric}
    voxelVolume (1,1) double {mustBePositive}
end

mask = maskVolume > 0;
conn = bwconncomp(mask, 26);
clusterSizes = cellfun(@numel, conn.PixelIdxList);

metrics = struct();
metrics.count = numel(clusterSizes);
metrics.totalVoxels = sum(clusterSizes);
metrics.voxelVolumeMM3 = voxelVolume;
metrics.totalVolumeML = metrics.totalVoxels * voxelVolume / 1000.0;
metrics.byCluster = clusterSizes;
end
