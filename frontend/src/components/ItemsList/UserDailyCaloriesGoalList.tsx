import { useState, useEffect } from 'react';
import { useAuth } from '../../auth/AuthProvider';
import { UserDailyCaloriesGoalCreateForm } from '../Forms/UserDailyCaloriesGoalCreateForm';
import { UserDailyCaloriesGoalRecommendationForm } from '../Forms/UserDailyCaloriesRecommendationForm';
import { todayLocalISO } from '../../utils/date';


interface Props {
    updateUserDailyCaloriesGoal: boolean;
    onUpdateUserDailyCaloriesGoal: (value: boolean) => void;
}

type UserDailyCaloriesGoalEntry = {
    id: number;
    objective: string | null;
    amount_of_calories: number;
    date: string;
};

type DailySummary = {
    date: string;
    goal: number | null;
    consumed: number;
    remaining: number | null;
    objective: string | null;
};

export const UserDailyCaloriesGoalList = ({ updateUserDailyCaloriesGoal, onUpdateUserDailyCaloriesGoal }: Props) => {
    const auth = useAuth();
    const user_id = auth.getUserId();

    const [lastUserDailyCaloriesGoal, setLastUserDailyCaloriesGoal] = useState<UserDailyCaloriesGoalEntry | null>(null);

    const [open1, setOpen1] = useState(false);
    const [open2, setOpen2] = useState(false);
    const [summary, setSummary] = useState<DailySummary | null>(null);

    const fetchSummary = () => {
        fetch(`http://localhost:8000/api/user-daily-calories-goal/${user_id}/summary?day=${todayLocalISO()}`)
            .then(response => (response.ok ? response.json() : null))
            .then(data => setSummary(data))
            .catch(() => setSummary(null));
    };

    const fetchData = () => {

        fetch(`http://localhost:8000/api/user-daily-calories-goal/${user_id}/last`, {
            method: 'GET',
            headers: {
                'Content-Type': 'application/json',
            },
        })
            .then(response => {
                if (!response.ok) {
                    throw new Error('Network response was not ok');
                }
                return response.json()
            })
            .then(data => {
                setLastUserDailyCaloriesGoal(data);
            })
            .catch(error => {
                console.error('Error fetching data:', error)
                setLastUserDailyCaloriesGoal(null);
            });
    };

    useEffect(() => {
        if (updateUserDailyCaloriesGoal) {
            fetchData();
            fetchSummary();
            onUpdateUserDailyCaloriesGoal(false);
        }
    }, [updateUserDailyCaloriesGoal]);

    const handleNewUserDailyCaloriesGoal = () => {
        fetchData();
        fetchSummary();
    };

    useEffect(() => {
        fetchData();
        fetchSummary();
    }, []);
    return (
        <div className="h-full flex flex-col overflow-ayto">
            <div className="border-t border-gray-300 my-3"></div>
            <div className="text-3xl text-slate-900 ml-3 font-bold flex items-center">
                <span>Mi Objetivo Diario de Calorías</span>
                <button onClick={() => setOpen1(true)} className="text-lg bg-slate-800 hover:bg-slate-600 py-1 px-5 ml-auto rounded-full text-slate-100 font-semibold focus:outline-none">
                    + Objetivo diario
                </button>
                <button onClick={() => setOpen2(true)} className="text-lg bg-slate-800 hover:bg-slate-600 py-1 px-5 ml-2 rounded-full text-slate-100 font-semibold focus:outline-none">
                    + Recomendación
                </button>
            </div>
            <div className="border-t border-gray-300 my-4"></div>
            {summary && summary.goal !== null && (
                <div className="flex flex-col gap-4 p-4">
                    <div className="bg-slate-100 text-gray-700 shadow-md rounded-lg p-4 flex flex-col">
                        <div className="text-xl font-semibold">Hoy</div>
                        <div className="grid grid-cols-3 gap-4 mt-2 text-center">
                            <div>
                                <div className="text-sm text-gray-500">Objetivo</div>
                                <div className="text-2xl font-bold">{Math.round(summary.goal)} cal</div>
                            </div>
                            <div>
                                <div className="text-sm text-gray-500">Consumido</div>
                                <div className="text-2xl font-bold">{Math.round(summary.consumed)} cal</div>
                            </div>
                            <div>
                                <div className="text-sm text-gray-500">{(summary.remaining ?? 0) >= 0 ? 'Restante' : 'Excedido'}</div>
                                <div className="text-2xl font-bold">{Math.round(Math.abs(summary.remaining ?? 0))} cal</div>
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {lastUserDailyCaloriesGoal && (
                <div>
                    <div className="flex flex-col gap-4 p-4">
                        <div className="bg-gray-100 text-gray-700 shadow-md rounded-lg p-4 flex flex-col hover:shadow-lg transition-shadow duration-300 transform">
                            <div className="text-3xl font-semibold">Calorías: </div>
                            <div className="text-gray-700">{lastUserDailyCaloriesGoal.amount_of_calories} cal</div>
                            {lastUserDailyCaloriesGoal.objective && (
                                <div className="text-sm text-gray-500 mt-1">Objetivo: {lastUserDailyCaloriesGoal.objective}</div>
                            )}
                        </div>
                    </div>
                </div>
            )}



            {open1 && <UserDailyCaloriesGoalCreateForm set_open_form={setOpen1} on_new_user_daily_calories_goal={handleNewUserDailyCaloriesGoal}></UserDailyCaloriesGoalCreateForm>}
            {open2 && <UserDailyCaloriesGoalRecommendationForm set_open_form={setOpen2} on_new_user_daily_calories_goal={handleNewUserDailyCaloriesGoal}></UserDailyCaloriesGoalRecommendationForm>}
        </div>
    );
};