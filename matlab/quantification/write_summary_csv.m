function write_summary_csv(summaryStruct, outPath)
%WRITE_SUMMARY_CSV Persist summary struct to CSV.

arguments
    summaryStruct (1,1) struct
    outPath (1,:) char
end

fid = fopen(outPath, 'w');
if fid == -1
    error('Unable to open %s for writing', outPath);
end
cleanup = onCleanup(@() fclose(fid));

fields = fieldnames(summaryStruct);
fprintf(fid, '%s\n', strjoin(fields, ','));
values = cellfun(@(f) string(summaryStruct.(f)), fields, 'UniformOutput', false);
fprintf(fid, '%s\n', strjoin(values, ','));
end
