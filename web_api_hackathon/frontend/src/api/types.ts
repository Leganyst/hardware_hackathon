export interface SensorDto {
  id: number;
  name: string;
  slug: string;
  unit: string;
  created_at: string;
}

export interface ReadingDto {
  id: number;
  sensor_id: number;
  sensor_slug: string | null;
  timestamp: string;
  value: number;
}

export interface SensorPointDto {
  sensor_id: number;
  sensor_name: string;
  sensor_slug: string;
  unit: string;
  last_value: number | null;
  last_timestamp: string | null;
  min_value: number | null;
  max_value: number | null;
  avg_value: number | null;
  samples: number;
}
