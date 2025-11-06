function generate_report(subject_id, wmhMetrics, pvsMetrics, outPath)
%GENERATE_REPORT Produce a simple PDF report summarizing metrics.

arguments
    subject_id (1,:) char
    wmhMetrics (1,1) struct
    pvsMetrics (1,1) struct
    outPath (1,:) char
end

fig = figure('Visible', 'off', 'Position', [100, 100, 800, 600]);
tl = tiledlayout(fig, 2, 1, 'TileSpacing', 'compact', 'Padding', 'compact');

nexttile(tl);
bar([wmhMetrics.totalVolumeML, pvsMetrics.totalVolumeML]);
set(gca, 'XTickLabel', {'WMH', 'PVS'});
ylabel('Volume (mL)');
title(sprintf('Lesion Burden for %s', subject_id), 'Interpreter', 'none');

nexttile(tl);
bar([wmhMetrics.count, pvsMetrics.count], 'FaceColor', [0.4, 0.6, 0.9]);
set(gca, 'XTickLabel', {'WMH Lesions', 'PVS Clusters'});
ylabel('Count');

sgtitle(sprintf('CVD Biomarker Summary: %s', subject_id), 'Interpreter', 'none');

exportgraphics(fig, outPath, 'ContentType', 'vector');
close(fig);
end
