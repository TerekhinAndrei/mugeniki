// Пакет resend 6.x отдаёт типы только через exports, а в сборке нет index.d.mts,
// поэтому объявляем минимальный контракт, который использует route.
declare module "resend" {
  export type SendOptions = {
    from: string;
    to: string | string[];
    replyTo?: string;
    subject: string;
    html?: string;
    text?: string;
  };

  export type SendResult = {
    data: unknown;
    error: { message: string; name?: string } | null;
  };

  export class Resend {
    constructor(apiKey?: string);
    emails: {
      send(options: SendOptions): Promise<SendResult>;
    };
  }
}