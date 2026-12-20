import { z } from "zod";

export const bookSchema = z
  .object({
    title: z.string()
      .min(2, "Название должно содержать минимум 2 символа")
      .max(100, "Название слишком длинное"),

    author: z.string()
      .min(2, "Укажите имя автора"),

    genre: z.string()
      .min(1, "Выберите жанр"),

    customGenre: z.string(),

    year: z.number()
      .int("Год должен быть целым числом")
      .min(1, "Год должен быть больше нуля")
      .max(new Date().getFullYear(), "Год не может быть в будущем"),

    pages: z.number()
      .int("Количество страниц должно быть целым числом")
      .min(1, "В книге должна быть хотя бы одна страница"),

    description: z.string()
      .min(20, "Описание должно содержать минимум 20 символов")
      .max(1000, "Описание слишком длинное"),
  })
  .superRefine((data, context) => {
    if (data.genre === "Другое" && data.customGenre.trim().length < 2) {
      context.addIssue({
        code: "custom",
        path: ["customGenre"],
        message: "Укажите название собственного жанра",
      });
    }
  });

export type BookFormData = z.infer<typeof bookSchema>;