import { apiClient } from "./client";
import { ReadingDto, SensorDto, SensorPointDto } from "./types";

export const fetchSensors = async (): Promise<SensorDto[]> => {
  const { data } = await apiClient.get<SensorDto[]>("/sensors");
  return data;
};

export const fetchSummary = async (hours: number): Promise<SensorPointDto[]> => {
  const { data } = await apiClient.get<SensorPointDto[]>("/sensors/summary", {
    params: { hours },
  });
  return data;
};

export const fetchReadings = async (
  sensorSlug: string,
  limit = 100,
  sort: "asc" | "desc" = "asc"
): Promise<ReadingDto[]> => {
  const { data } = await apiClient.get<ReadingDto[]>("/readings", {
    params: { sensor_slug: sensorSlug, limit, sort },
  });
  return data;
};
