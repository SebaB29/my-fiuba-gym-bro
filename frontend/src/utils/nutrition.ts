// Keep these in sync with backend/src/config/nutrition.py.
export const SEX_OPTIONS = ['Masculino', 'Femenino'] as const;

export const ACTIVITY_LEVELS = [
    { value: 'Sedentario', label: 'Sedentario (poco o nada de ejercicio)' },
    { value: 'Ligero', label: 'Ligero (1-3 días por semana)' },
    { value: 'Moderado', label: 'Moderado (3-5 días por semana)' },
    { value: 'Intenso', label: 'Intenso (6-7 días por semana)' },
    { value: 'Muy intenso', label: 'Muy intenso (trabajo físico o entrenamiento doble)' },
] as const;

export const OBJECTIVES = ['Pérdida de peso', 'Mantenimiento', 'Ganancia de peso'] as const;
