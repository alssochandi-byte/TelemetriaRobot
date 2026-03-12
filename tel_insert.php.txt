<?php
//echo "hola";
require_once("config_tel.php");

$data = file_get_contents("php://input");
$json = json_decode($data, true);

$received_at = date('Y-m-d H:i:s');

$end_device_ids = $json['end_device_ids'];
$device_id = $end_device_ids['device_id'];
$application_id = $end_device_ids['application_ids']['application_id'];

$uplink_message = $json['uplink_message'];
$decoded_payload = $uplink_message['decoded_payload'] ?? [];

// === TUS DATOS DECODIFICADOS ===
$BatV = $decoded_payload['BATV'] ?? 0;
$GPS = $decoded_payload['GPS'] ?? "";
$VIBRATION_STATE = $decoded_payload['VIBRATION_STATE'] ?? "";

$sqlCommand = "
    INSERT INTO telemetria (
        device_id, application_id, received_at,
        BatV, GPS, VIBRATION_STATE
    ) VALUES (?, ?, ?, ?, ?, ?)
";

if ($stmt = mysqli_prepare($conn, $sqlCommand)) {

    mysqli_stmt_bind_param(
        $stmt,
        'sssiss',
        $device_id,
        $application_id,
        $received_at,
        $BatV,
        $GPS,
        $VIBRATION_STATE
    );

    if (mysqli_stmt_execute($stmt)) {
        echo "1"; 
    } else {
        echo "Error al ejecutar la consulta: " . mysqli_stmt_error($stmt);
    }

    mysqli_stmt_close($stmt);
} else {
    echo "Error al preparar la consulta: " . mysqli_error($conn);
}
