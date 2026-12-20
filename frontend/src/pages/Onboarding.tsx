import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../auth/AuthProvider';
import { todayLocalISO } from '../utils/date';
import { ACTIVITY_LEVELS, SEX_OPTIONS } from '../utils/nutrition';
import { API_BASE_URL } from '../config/api';

// Error details from FastAPI: a string for HTTPException, a list for validation errors.
const errorMessage = async (response: Response): Promise<string> => {
    try {
        const body = await response.json();
        if (typeof body?.detail === 'string') return body.detail;
        if (Array.isArray(body?.detail)) return body.detail.map((d: { msg: string }) => d.msg).join(' ');
    } catch {
        // fall through
    }
    return 'No se pudieron guardar tus datos. Intentá nuevamente.';
};

const fieldClass =
    'shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:shadow-outline';
const labelClass = 'block text-gray-700 text-sm font-bold mb-2';

export const Onboarding = () => {
    const auth = useAuth();
    const navigate = useNavigate();
    const user_id = auth.getUserId();

    const [sex, set_sex] = useState('');
    const [birth_date, set_birth_date] = useState('');
    const [weight, set_weight] = useState('');
    const [height, set_height] = useState('');
    const [activity_level, set_activity_level] = useState('');
    const [measured_on] = useState(todayLocalISO());

    const [error, set_error] = useState<string | null>(null);
    const [submitting, set_submitting] = useState(false);

    async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
        event.preventDefault();
        set_error(null);
        set_submitting(true);
        try {
            const response = await fetch(`${API_BASE_URL}/user-profile/${user_id}/onboarding`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    sex,
                    birth_date,
                    weight: Number(weight),
                    height: Number(height),
                    activity_level,
                    measured_on,
                }),
            });
            if (!response.ok) {
                set_error(await errorMessage(response));
                return;
            }
            auth.setOnboardingComplete(true);
            navigate('/home');
        } catch (err) {
            console.error('Error al guardar el onboarding:', err);
            set_error('No se pudo conectar con el servidor.');
        } finally {
            set_submitting(false);
        }
    }

    function handleSignOut() {
        auth.signOut();
        navigate('/login');
    }

    return (
        <div className="min-h-screen w-full bg-slate-100 flex justify-center items-start py-10 px-4">
            <form onSubmit={handleSubmit} className="bg-white shadow-md rounded-lg w-full max-w-2xl p-8">
                <h1 className="text-2xl font-semibold text-slate-700 mb-2">Antes de empezar</h1>
                <p className="text-gray-600 text-sm mb-6">
                    Necesitamos estos datos para calcular tu objetivo de calorías y personalizar la app.
                    Podés cambiarlos después desde tu perfil.
                </p>

                <section className="mb-6">
                    <h2 className="text-lg font-semibold text-slate-700 mb-3">Sobre vos</h2>
                    <div className="grid md:grid-cols-2 gap-4">
                        <div>
                            <label className={labelClass} htmlFor="sex">Sexo</label>
                            <select id="sex" value={sex} onChange={(e) => set_sex(e.target.value)} className={fieldClass} required>
                                <option value="" disabled>Selecciona una opción</option>
                                {SEX_OPTIONS.map((option) => (
                                    <option key={option} value={option}>{option}</option>
                                ))}
                            </select>
                        </div>
                        <div>
                            <label className={labelClass} htmlFor="birth_date">Fecha de nacimiento</label>
                            <input
                                id="birth_date"
                                type="date"
                                value={birth_date}
                                onChange={(e) => set_birth_date(e.target.value)}
                                max={todayLocalISO()}
                                className={fieldClass}
                                required
                            />
                        </div>
                    </div>
                </section>

                <section className="mb-6">
                    <h2 className="text-lg font-semibold text-slate-700 mb-3">Tus medidas actuales</h2>
                    <div className="grid md:grid-cols-2 gap-4">
                        <div>
                            <label className={labelClass} htmlFor="weight">Peso [kg]</label>
                            <input
                                id="weight"
                                type="number"
                                step="0.1"
                                min={25}
                                max={300}
                                value={weight}
                                onChange={(e) => set_weight(e.target.value)}
                                placeholder="ej. 70.5"
                                className={fieldClass}
                                required
                            />
                        </div>
                        <div>
                            <label className={labelClass} htmlFor="height">Altura [cm]</label>
                            <input
                                id="height"
                                type="number"
                                step="0.5"
                                min={100}
                                max={250}
                                value={height}
                                onChange={(e) => set_height(e.target.value)}
                                placeholder="ej. 175"
                                className={fieldClass}
                                required
                            />
                        </div>
                    </div>
                </section>

                <section className="mb-6">
                    <h2 className="text-lg font-semibold text-slate-700 mb-3">¿Cuánto ejercicio hacés normalmente?</h2>
                    <div className="flex flex-col gap-2">
                        {ACTIVITY_LEVELS.map((level) => (
                            <label
                                key={level.value}
                                className={`flex items-center gap-3 border rounded p-3 cursor-pointer ${activity_level === level.value ? 'border-slate-700 bg-slate-50' : 'border-gray-300'}`}
                            >
                                <input
                                    type="radio"
                                    name="activity_level"
                                    value={level.value}
                                    checked={activity_level === level.value}
                                    onChange={(e) => set_activity_level(e.target.value)}
                                    required
                                />
                                <span className="text-gray-700">{level.label}</span>
                            </label>
                        ))}
                    </div>
                </section>

                {error && <p className="text-red-700 bg-red-50 rounded p-3 mb-4 text-sm">{error}</p>}

                <div className="flex items-center justify-between">
                    <button
                        type="button"
                        onClick={handleSignOut}
                        className="text-slate-600 hover:text-slate-800 underline text-sm"
                    >
                        Cerrar sesión
                    </button>
                    <button
                        type="submit"
                        disabled={submitting}
                        className="bg-slate-700 hover:bg-slate-800 disabled:bg-slate-400 text-white font-semibold py-2 px-6 rounded focus:outline-none focus:shadow-outline"
                    >
                        {submitting ? 'Guardando…' : 'Guardar y continuar'}
                    </button>
                </div>
            </form>
        </div>
    );
};
