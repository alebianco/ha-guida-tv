export interface ChannelDict {
  id: number;
  name: string;
  logo: string | null;
  logo_dark: string | null;
}

/** As the get_programmes action and the guida_tv/programmes command return it. */
export interface ProgrammeDict {
  channel_id: number;
  channel: string | null;
  title: string;
  start: string;
  end: string;
  minutes: number;
  genre: string | null;
  subgenre: string | null;
  category: string;
  synopsis: string | null;
}

export type View = "now" | "today" | "tomorrow";

export interface CardConfig {
  type: string;
  followed_player?: string;
  default_view?: View;
  /** A CSS length: the card keeps it and its lists scroll inside. */
  height?: string;
}

/** The small part of Home Assistant's frontend object the card uses. */
export interface HomeAssistant {
  states: Record<string, { state: string; attributes: Record<string, unknown> } | undefined>;
  themes?: { darkMode?: boolean };
  language?: string;
  locale?: { language?: string };
  callWS<T>(msg: Record<string, unknown>): Promise<T>;
  callService(domain: string, service: string, data?: Record<string, unknown>): Promise<unknown>;
}
