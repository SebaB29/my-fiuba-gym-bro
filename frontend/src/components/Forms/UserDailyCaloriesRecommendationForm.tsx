import { useState, useEffect } from "react";
import { ModalSuccess } from "../ModalSuccess";
import { useAuth } from '../../auth/AuthProvider';
import { todayLocalISO } from '../../utils/date';
import { ACTIVITY_LEVELS, OBJECTIVES, SEX_OPTIONS } from '../../utils/nutrition';

interface Props {
    set_open_form: (value: boolean) => void;
    on_new_user_daily_calories_goal: () => void;
}

type LastHealthData = {
    weight: number;
    height: number;
} | null;

type Profile = {
    sex: string | null;
    birth_date: string | null;
    activity_level: string | null;
} | null;

// Error details from FastAPI: a string for HTTPException, a list for validation errors.
const errorMessage = async (response: Response): Promise<string> => {
    try {
        const body = await response.json();
        if (typeof body?.detail === 'string') return body.detail;
        if (Array.isArray(body?.detail)) return body.detail.map((d: { msg: string }) => d.msg).join(' ');
    } catch {
        // fall through
    }
    return 'No se pudo completar la operación. Intentá nuevamente.';
};

export const UserDailyCaloriesGoalRecommendationForm = ({ set_open_form, on_new_user_daily_calories_goal }: Props) => {
    const auth = useAuth();
    const user_id = auth.getUserId();

    const [lastUserHealthData, setLastUserHealthData] = useState<LastHealthData>(null);
    const [profile, setProfile] = useState<Profile>(null);
    const [loading, setLoading] = useState(true);

    const [objective, set_objective] = useState('');
    const [sex, set_sex] = useState('');
    const [birth_date, set_birth_date] = useState('');
    const [activity_level, set_activity_level] = useState('');
    const [error, set_error] = useState<string | null>(null);
    const [submitting, set_submitting] = useState(false);

    const [show_success_modal, set_show_success_modal] = useState(false);

    useEffect(() => {
        Promise.all([
            fetch(`http://localhost:8000/api/user-health-data/${user_id}/last`).then(r => (r.ok ? r.json() : null)),
            fetch(`http://localhost:8000/api/user-profile/${user_id}`).then(r => (r.ok ? r.json() : null)),
        ])
            .then(([health, userProfile]) => {
                setLastUserHealthData(health);
                setProfile(userProfile);
                set_sex(userProfile?.sex ?? '');
                set_birth_date(userProfile?.birth_date ?? '');
                set_activity_level(userProfile?.activity_level ?? '');
            })
            .catch(() => set_error('No se pudieron cargar tus datos. Revisá la conexión.'))
            .finally(() => setLoading(false));
    }, []);

    const profile_complete = Boolean(profile?.sex && profile?.birth_date && profile?.activity_level);
    const can_submit = Boolean(lastUserHealthData) && (profile_complete || Boolean(sex && birth_date && activity_level));

    function close_form() {
        set_open_form(false);
    }
    function handle_close_all() {
        set_show_success_modal(false);
        close_form();
    }

    async function save_profile_if_needed(): Promise<boolean> {
        if (profile_complete) return true;
        const response = await fetch(`http://localhost:8000/api/user-profile/${user_id}`, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ sex, birth_date, activity_level }),
        });
        if (!response.ok) {
            set_error(await errorMessage(response));
            return false;
        }
        return true;
    }

    async function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
        event.preventDefault();
        set_error(null);
        set_submitting(true);
        try {
            if (!(await save_profile_if_needed())) return;

            const response = await fetch(`http://localhost:8000/api/user-daily-calories-goal/${user_id}/recommendation`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ objective, date: todayLocalISO() }),
            });
            if (!response.ok) {
                set_error(await errorMessage(response));
                return;
            }
            set_show_success_modal(true);
            on_new_user_daily_calories_goal();
        } catch (err) {
            console.error("Error al realizar la solicitud:", err);
            set_error('No se pudo conectar con el servidor.');
        } finally {
            set_submitting(false);
        }
    }

    return (
        <>
            <div className="relative z-60">
                <div className="fixed inset-0 z-50 bg-gray-500 bg-opacity-75 transition-opacity"></div>
                <div className="fixed inset-0 z-50 w-screen overflow-y-auto flex justify-center items-center">
                    <form onSubmit={handleSubmit} className="bg-white shadow-md rounded-lg xl:w-2/4 p-10">
                        {loading && <p className="text-gray-500 mb-4">Cargando tus datos…</p>}

                        {!loading && !lastUserHealthData && (
                            <p className="text-amber-700 bg-amber-50 rounded p-3 mb-4 text-sm">
                                Primero cargá tu peso y altura para poder calcular tu objetivo.
                            </p>
                        )}

                        {!loading && !profile_complete && (
                            <>
                                <p className="text-gray-600 text-sm mb-4">
                                    Completá estos datos una sola vez para calcular tu gasto energético.
                                </p>
                                <div className="mb-4">
                                    <label className="block text-gray-700 text-sm font-bold mb-2" htmlFor="sex">Sexo</label>
                                    <select
                                        id="sex"
                                        value={sex}
                                        onChange={(e) => set_sex(e.target.value)}
                                        className="shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:shadow-outline"
                                        required
                                    >
                                        <option value="" disabled>Selecciona una opción</option>
                                        {SEX_OPTIONS.map((option) => (
                                            <option key={option} value={option}>{option}</option>
                                        ))}
                                    </select>
                                </div>
                                <div className="mb-4">
                                    <label className="block text-gray-700 text-sm font-bold mb-2" htmlFor="activity">Nivel de actividad física habitual</label>
                                    <select
                                        id="activity"
                                        value={activity_level}
                                        onChange={(e) => set_activity_level(e.target.value)}
                                        className="shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:shadow-outline"
                                        required
                                    >
                                        <option value="" disabled>Selecciona una opción</option>
                                        {ACTIVITY_LEVELS.map((level) => (
                                            <option key={level.value} value={level.value}>{level.label}</option>
                                        ))}
                                    </select>
                                </div>
                                <div className="mb-4">
                                    <label className="block text-gray-700 text-sm font-bold mb-2" htmlFor="birth_date">Fecha de nacimiento</label>
                                    <input
                                        type="date"
                                        id="birth_date"
                                        value={birth_date}
                                        onChange={(e) => set_birth_date(e.target.value)}
                                        className="shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:shadow-outline"
                                        max={todayLocalISO()}
                                        required
                                    />
                                </div>
                            </>
                        )}

                        <div className="mb-4">
                            <label className="block text-gray-700 text-sm font-bold mb-2" htmlFor="objective">
                                Objetivo a elegir
                            </label>
                            <select
                                value={objective}
                                onChange={(e) => set_objective(e.target.value)}
                                className="shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:shadow-outline"
                                id="objective"
                                required
                            >
                                <option value="" disabled>Selecciona un objetivo</option>
                                {OBJECTIVES.map((option) => (
                                    <option key={option} value={option}>{option}</option>
                                ))}
                            </select>
                        </div>

                        {error && <p className="text-red-700 bg-red-50 rounded p-3 mb-4 text-sm">{error}</p>}

                        <div className="flex items-center justify-end">
                            <button onClick={close_form} className="bg-slate-200 hover:bg-slate-300 text-slate-700 text-center font-semibold mr-4 py-2 px-4 rounded focus:outline-none focus:shadow-outline" type="button">
                                Cerrar
                            </button>
                            <button
                                type="submit"
                                disabled={!can_submit || submitting || loading}
                                className="bg-slate-700 hover:bg-slate-800 disabled:bg-slate-400 disabled:cursor-not-allowed text-white text-center font-semibold py-2 px-4 rounded focus:outline-none focus:shadow-outline"
                            >
                                {submitting ? 'Calculando…' : 'Calcular y guardar'}
                            </button>
                        </div>
                    </form>
                </div>
            </div>

            {show_success_modal &&
                <ModalSuccess title="¡Objetivo calculado!" description="Tu objetivo diario de calorías se calculó con tus datos y se guardó." route="/user-daily-calories-goal" button="Ir a mis calorías diarias" onClose={handle_close_all} />
            }
        </>
    )
}
