<?php
// configs/init_status.php
header('Content-Type: application/json');

function get_status($file) {
    if (file_exists($file)) {
        $content = file_get_contents($file);
        $data = json_decode($content, true);
        if ($data) {
            return $data;
        }
    }
    return ["total" => 0, "completed" => 0, "status" => "pending"];
}

$mysql_status = get_status(__DIR__ . '/mysql_status.json');
$mongo_status = get_status(__DIR__ . '/mongo_status.json');

$total_files = $mysql_status['total'] + $mongo_status['total'];
$completed_files = $mysql_status['completed'] + $mongo_status['completed'];

$percentage = 0;
if ($total_files > 0) {
    $percentage = round(($completed_files / $total_files) * 100);
}

// If both scripts report "completed", we are done.
// If the total files are 0, it means the Python scripts haven't started yet, or no dumps exist.
// We should probably rely on the status field or percentage.
$is_completed = ($mysql_status['status'] === 'completed' && $mongo_status['status'] === 'completed');

if ($total_files == 0 && file_exists(__DIR__ . '/mysql_status.json')) {
    // Edge case if 0 files to import but completed
    $is_completed = true;
    $percentage = 100;
}

// Ensure it reaches 100% when done
if ($is_completed) {
    $percentage = 100;
}

echo json_encode([
    'percentage' => $percentage,
    'total_files' => $total_files,
    'completed_files' => $completed_files,
    'mysql_status' => $mysql_status,
    'mongo_status' => $mongo_status,
    'is_completed' => $is_completed
]);
?>

