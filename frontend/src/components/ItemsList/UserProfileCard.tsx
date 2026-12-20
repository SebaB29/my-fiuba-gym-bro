import { useEffect, useState } from 'react';
import { useAuth } from '../../auth/AuthProvider';
import { ACTIVITY_LEVELS, SEX_OPTIONS } from '../../utils/nutrition';
import { todayLocalISO } from '../../utils/date';
import { API_BASE_URL } from '../../config/api';

type Profile = {
    id: number;
    sex: string | null;
    birth_date: string | null;
    activity_level: string | null;
};

const fieldClass = 'shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:shadow-outline';
const labelClass = 'block text-gray-700 text-sm font-bold mb-2';

const ageFrom = (birthDate: string): number => {
    const [y, m, d] = birthDate.split('-').map(Number);
    const today = new Date();
    let age = today.getFullYear() - y;
    if (today.getMonth() + 1 < m || (today.getMonth() + 1 === m && today.getDate() < d)) age -= 1;
    return age;
};

const activityLabel = (value: string | null) =>
    ACTIVITY_LEVELS.find((level) => level.value === value)?.label ?? 'Sin cargar';

export const UserProfileCard = () => {
    const auth = useAuth();
    const user_id = auth.getUserId();

    const [profile, setProfile] = useState<Profile | null>(null);
    const [editing, setEditing] = useState(false);
    const [sex, setSex] = useState('');
    const [birthDate, setBirthDate] = useState('');
    const [activityLevel, setActivityLevel] = useState('');
    const [error, setError] = useState<string | null>(null);
    const [saving, setSaving] = useState(false);

    const loadProfile = () => {
        fetch(`${API_BASE_URL}/user-profile/${user_id}`)
            .then(response => (response.ok ? response.json() : null))
            .then(data => setProfile(data))
            .catch(() => setProfile(null));
    };

    useEffect(() => {
        loadProfile();
    }, []);

    function startEditing() {
        setSex(profile?.sex ?? '');
        setBirthDate(profile?.birth_date ?? '');
        setActivityLevel(profile?.activity_level ?? '');
        setError(null);
        setEditing(true);
    }

    async function save(event: React.FormEvent<HTMLFormElement>) {
        event.preventDefault();
        setSaving(true);
        setError(null);
        try {
            const response = await fetch(`${API_BASE_URL}/user-profile/${user_id}`, {
                method: 'PUT',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ sex, birth_date: birthDate, activity_level: activityLevel }),
            });
            if (!response.ok) {
                const body = await response.json().catch(() => null);
                setError(typeof body?.detail === 'string' ? body.detail : 'No se pudieron guardar los cambios.');
                return;
            }
            setProfile(await response.json());
            setEditing(false);
        } catch {
            setError('No se pudo conectar con el servidor.');
        } finally {
            setSaving(false);
        }
    }

    if (!profile) return null;

    return (
        <div className="px-2 pb-2">
            <div className="flex justify-between items-center mb-2">
                <h2 className="text-xl font-semibold ml-2 pl-2">Mis datos personales</h2>
                {!editing && (
                    <button onClick={startEditing} className="text-sm text-slate-700 underline hover:text-slate-900">
                        Editar
                    </button>
                )}
            </div>

            {!editing && (
                <div className="bg-gray-100 text-gray-700 shadow-md rounded-lg p-4 grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div>
                        <div className="text-sm text-gray-500">Sexo</div>
                        <div className="font-semibold">{profile.sex ?? 'Sin cargar'}</div>
                    </div>
                    <div>
                        <div className="text-sm text-gray-500">Edad</div>
                        <div className="font-semibold">
                            {profile.birth_date ? `${ageFrom(profile.birth_date)} años` : 'Sin cargar'}
                        </div>
                    </div>
                    <div>
                        <div className="text-sm text-gray-500">Nivel de actividad</div>
                        <div className="font-semibold">{activityLabel(profile.activity_level)}</div>
                    </div>
                </div>
            )}

            {editing && (
                <form onSubmit={save} className="bg-gray-100 text-gray-700 shadow-md rounded-lg p-4 grid grid-cols-1 md:grid-cols-2 gap-4">
                    <div>
                        <label className={labelClass} htmlFor="profile_sex">Sexo</label>
                        <select id="profile_sex" value={sex} onChange={(e) => setSex(e.target.value)} className={fieldClass} required>
                            <option value="" disabled>Selecciona una opción</option>
                            {SEX_OPTIONS.map((option) => (
                                <option key={option} value={option}>{option}</option>
                            ))}
                        </select>
                    </div>
                    <div>
                        <label className={labelClass} htmlFor="profile_birth">Fecha de nacimiento</label>
                        <input
                            id="profile_birth"
                            type="date"
                            value={birthDate}
                            max={todayLocalISO()}
                            onChange={(e) => setBirthDate(e.target.value)}
                            className={fieldClass}
                            required
                        />
                    </div>
                    <div className="md:col-span-2">
                        <label className={labelClass} htmlFor="profile_activity">Nivel de actividad física habitual</label>
                        <select id="profile_activity" value={activityLevel} onChange={(e) => setActivityLevel(e.target.value)} className={fieldClass} required>
                            <option value="" disabled>Selecciona una opción</option>
                            {ACTIVITY_LEVELS.map((level) => (
                                <option key={level.value} value={level.value}>{level.label}</option>
                            ))}
                        </select>
                    </div>

                    {error && <p className="md:col-span-2 text-red-700 bg-red-50 rounded p-3 text-sm">{error}</p>}

                    <div className="md:col-span-2 flex justify-end gap-3">
                        <button type="button" onClick={() => setEditing(false)} className="bg-slate-200 hover:bg-slate-300 text-slate-700 font-semibold py-2 px-4 rounded">
                            Cancelar
                        </button>
                        <button type="submit" disabled={saving} className="bg-slate-700 hover:bg-slate-800 disabled:bg-slate-400 text-white font-semibold py-2 px-4 rounded">
                            {saving ? 'Guardando…' : 'Guardar'}
                        </button>
                    </div>
                </form>
            )}
        </div>
    );
};
