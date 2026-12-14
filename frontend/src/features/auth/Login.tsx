import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Eye, EyeOff, ArrowRight } from "lucide-react";
import { Brand, Banner, Language } from "@/app/layouts/Shell";
import { Button } from "@/components/ui/button";
import { tr } from "@/lib/text";
const schema = z.object({ email: z.email(), password: z.string().min(6), remember: z.boolean() });
export default function Login() {
  const [visible, set] = useState(false),
    [help, show] = useState(false),
    navigate = useNavigate();
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm({ resolver: zodResolver(schema) });
  return (
    <div className="login">
      <section>
        <Brand />
        <svg viewBox="0 0 500 180" aria-hidden>
          <path
            d="M0 96H135L165 40L200 148L241 10L275 120L300 96H500"
            fill="none"
            stroke="#2dd4bf"
            strokeWidth="3"
          />
          {[35, 75, 115, 340, 380, 420, 460].map((x) => (
            <circle key={x} cx={x} cy="96" r="6" fill="#5eead4" />
          ))}
        </svg>
        <h1>{tr("Recuperación inteligente. Resiliencia centrada en las personas.")}</h1>
      </section>
      <form
        noValidate
        onSubmit={(e) =>
          void handleSubmit(async (v) => {
            await new Promise((resolve) => setTimeout(resolve, 350));
            if (v.remember) localStorage.setItem("remember", "1");
            void navigate("/dashboard");
          })(e)
        }
      >
        <Language />
        <h2>{tr("Acceso de demostración")}</h2>
        <Banner />
        <p>{tr("Sin autenticación real. Usa solo datos ficticios.")}</p>
        <label>
          {tr("Correo electrónico")}
          <input type="email" spellCheck={false} autoComplete="off" {...register("email")} />
        </label>
        {errors.email && <p role="alert">{tr("Introduce un correo válido")}</p>}
        <label>
          {tr("Contraseña")}
          <input
            type={visible ? "text" : "password"}
            autoComplete="off"
            {...register("password")}
          />
        </label>
        <button
          type="button"
          className="row"
          onClick={() => {
            set(!visible);
          }}
        >
          {visible ? <EyeOff /> : <Eye />}
          {visible ? tr("Ocultar") : tr("Mostrar")}
        </button>
        {errors.password && <p role="alert">{tr("Mínimo seis caracteres")}</p>}
        <label className="row">
          <input type="checkbox" {...register("remember")} />
          {tr("Recordar sesión")}
        </label>
        <button
          type="button"
          className="link"
          onClick={() => {
            show(!help);
          }}
        >
          {tr("Recuperar contraseña")}
        </button>
        {help && <p>{tr("Recuperación no disponible. Accede directamente al entorno demo.")}</p>}
        <Button variant="outline" disabled={isSubmitting}>
          {isSubmitting ? tr("Cargando…") : tr("Ingresar")}
        </Button>
        <Link className="btn enter" to="/dashboard">
          {tr("Entrar al entorno demo")}
          <ArrowRight />
        </Link>
      </form>
    </div>
  );
}
