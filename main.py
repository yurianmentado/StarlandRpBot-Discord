# =================================================================
# STARLAND RP BOT - CONFIGURACIÓN FINAL (TODO INCLUIDO)
# =================================================================

# 1. IMPORTACIONES Y CONFIGURACIÓN INICIAL
# ESTA LÍNEA DEBE ESTAR PEGADA AL MARGEN IZQUIERDO.
import discord
from discord.ext import commands
from discord import app_commands
import os
import datetime
from datetime import timedelta
import json 
import pathlib
from keep_alive import keep_alive # <--- IMPORTACIÓN CLAVE para mantener el bot 24/7

# Cargar el Token desde las Variables Secretas de Replit
TOKEN = os.getenv('DISCORD_TOKEN') 

# URL para la imagen de bienvenida (RUEDAS DE LA FORTUNA). DEBES CAMBIAR ESTO.
WELCOME_IMAGE_URL = "URL_DE_LA_IMAGEN_DE_LAS_RUEDAS_DE_LA_FORTUNA_AQUI" 

# Configurar los Intents (PERMISOS)
# ¡RECUERDA ACTIVAR ESTOS 3 EN EL PORTAL DE DESARROLLADORES DE DISCORD!
intents = discord.Intents.default()
intents.members = True          # Para logs de miembros, bienvenida, roles, etc.
intents.message_content = True  # Para logs de mensajes y el sistema de counting.
intents.presences = True        # Para logs de actividad de miembros.

# Inicializar el Bot 
bot = commands.Bot(command_prefix=None, intents=intents) 

# Ruta al archivo de configuración (para persistencia)
CONFIG_PATH = pathlib.Path("config.json")
config = {} 

# =================================================================
# 2. FUNCIONES DE CONFIGURACIÓN Y PERSISTENCIA (ACTUALIZADO CON COUNTING)
# =================================================================

def load_config():
    """Carga la configuración de los canales y el estado de counting desde config.json."""
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH, 'r') as f:
            try:
                data = json.load(f)
                return {
                    "welcome_channels": data.get("welcome_channels", {}),
                    "log_channels": data.get("log_channels", {}),
                    "counting_channels": data.get("counting_channels", {}),
                    "counting_state": data.get("counting_state", {})
                }
            except json.JSONDecodeError:
                 return {"welcome_channels": {}, "log_channels": {}, "counting_channels": {}, "counting_state": {}} 
    return {"welcome_channels": {}, "log_channels": {}, "counting_channels": {}, "counting_state": {}} 

def save_config(new_config):
    """Guarda la configuración en el archivo config.json."""
    with open(CONFIG_PATH, 'w') as f:
        json.dump(new_config, f, indent=4)

def get_welcome_channel_id(guild_id):
    """Obtiene el ID del canal de bienvenida/Roblox."""
    guild_id_str = str(guild_id)
    return config['welcome_channels'].get(guild_id_str)

def get_log_channel_id(guild_id):
    """Obtiene el ID del canal de logs."""
    guild_id_str = str(guild_id)
    return config['log_channels'].get(guild_id_str)

# --- Funciones Específicas para COUNTING ---
def get_counting_channel_id(guild_id):
    """Obtiene el ID del canal de counting."""
    guild_id_str = str(guild_id)
    return config.get('counting_channels', {}).get(guild_id_str)

def get_counting_state(guild_id):
    """Obtiene el estado actual del contador: (next_number, last_user_id)."""
    guild_id_str = str(guild_id)
    # Devuelve (1, None) si no hay estado, para empezar desde 1.
    return config.get('counting_state', {}).get(guild_id_str, {"next_number": 1, "last_user_id": None})


# --- Función Auxiliar para Enviar Logs ---
async def send_log_embed(guild_id, embed):
    """Busca el canal de logs y envía el embed."""
    channel_id = get_log_channel_id(guild_id)
    if not channel_id:
        return

    log_channel = bot.get_channel(int(channel_id))
    if log_channel:
        embed.timestamp = datetime.datetime.now(datetime.timezone.utc)

        try:
            await log_channel.send(embed=embed)
        except discord.Forbidden:
            print(f"❌ ERROR DE PERMISO: El bot no puede enviar logs al canal {channel_id}.")


# =================================================================
# 3. EVENTOS DE SINCRONIZACIÓN Y CARGA DE CONFIG
# =================================================================

@bot.event
async def on_ready():
    """Carga la configuración, notifica la conexión y sincroniza globalmente."""
    global config
    config = load_config()

    print(f'🤖 ¡Bot conectado como {bot.user}!')
    print('----------------------------------')

    # Intenta sincronizar comandos.
    try:
        await bot.tree.sync() 
    except Exception as e:
        print(f"Advertencia: No se pudo realizar la sincronización global: {e}")

    await bot.change_presence(activity=discord.Game(name="¡Moderando Starland RP!"))

# =================================================================
# 4. COMANDOS DE CONFIGURACIÓN Y SINCRONIZACIÓN
# =================================================================

# ------------------------------
# COMANDO DE CONFIGURACIÓN: /setwelcomechannel (PRIVADO)
# ------------------------------
@bot.tree.command(name="setwelcomechannel", description="Configura el canal para mensajes de bienvenida y despedida.")
@app_commands.checks.has_permissions(manage_guild=True)
async def set_welcome_channel(interaction: discord.Interaction, canal: discord.TextChannel):
    global config
    guild_id = str(interaction.guild_id)

    config['welcome_channels'][guild_id] = str(canal.id)
    save_config(config)

    await interaction.response.send_message(
        f"🎉 **¡Canal de Bienvenida Configurado!**\nLos mensajes de bienvenida y despedida se enviarán ahora a {canal.mention}.",
        ephemeral=True
    )

# ------------------------------
# COMANDO DE CONFIGURACIÓN: /setlogchannel (PRIVADO)
# ------------------------------
@bot.tree.command(name="setlogchannel", description="Configura el canal para registros (logs) de seguridad.")
@app_commands.checks.has_permissions(manage_guild=True)
async def set_log_channel(interaction: discord.Interaction, canal: discord.TextChannel):
    global config
    guild_id = str(interaction.guild_id)

    if 'log_channels' not in config:
        config['log_channels'] = {}

    config['log_channels'][guild_id] = str(canal.id)
    save_config(config)

    await interaction.response.send_message(
        f"🔒 **¡Canal de Registros Configurado!**\nTodos los logs de seguridad se enviarán ahora a {canal.mention}.",
        ephemeral=True
    )

# ------------------------------
# COMANDO DE CONFIGURACIÓN: /setcountingchannel (PRIVADO)
# ------------------------------
@bot.tree.command(name="setcountingchannel", description="Configura el canal dedicado al juego de Counting.")
@app_commands.checks.has_permissions(manage_guild=True)
async def set_counting_channel(interaction: discord.Interaction, canal: discord.TextChannel):
    global config
    guild_id = str(interaction.guild_id)

    if 'counting_channels' not in config:
        config['counting_channels'] = {}

    config['counting_channels'][guild_id] = str(canal.id)

    # Inicializa el contador si no existe o lo resetea
    if 'counting_state' not in config: config['counting_state'] = {}
    config['counting_state'][guild_id] = {"next_number": 1, "last_user_id": None}

    save_config(config)

    await interaction.response.send_message(
        f"🔢 **¡Canal de Counting Configurado!**\nEl juego de conteo se jugará ahora en {canal.mention}. El próximo número es **1**.",
        ephemeral=True
    )


# ------------------------------
# COMANDO DE SINCRONIZACIÓN: /sync (PÚBLICO)
# ------------------------------
@bot.tree.command(name="sync", description="Sincroniza los comandos de barra inmediatamente con el servidor actual.")
@app_commands.checks.has_permissions(administrator=True) 
async def sync_slash(interaction: discord.Interaction):

    await interaction.response.defer(ephemeral=False) 

    try:
        synced = await bot.tree.sync(guild=interaction.guild) 

        await interaction.followup.send(
            f"✅ ¡Sincronización completa! **{len(synced)} comandos** actualizados en el servidor. (Reinicia Discord si no los ves)",
            ephemeral=False 
        )
    except Exception as e:
        await interaction.followup.send(
            f"❌ Error al sincronizar: {e}",
            ephemeral=False 
        )

# =================================================================
# 5. COMANDOS DE MODERACIÓN Y UTILIDAD
# =================================================================

# --- COMANDOS PRIVADOS (ephemeral=True) ---

@bot.tree.command(name="clear", description="Borra un número específico de mensajes en el canal.")
@app_commands.checks.has_permissions(manage_messages=True)
async def clear_slash(interaction: discord.Interaction, cantidad: int):
    if cantidad > 100 or cantidad <= 0:
        await interaction.response.send_message("El límite es de 1 a 100 mensajes a la vez.", ephemeral=True) 
        return

    await interaction.response.defer(ephemeral=True) 

    try:
        deleted = await interaction.channel.purge(limit=cantidad)
        await interaction.followup.send(f'🧹 **{len(deleted)} mensajes eliminados.**', ephemeral=True) 
    except discord.Forbidden:
        await interaction.followup.send("❌ El bot necesita el permiso 'Gestionar Mensajes'.", ephemeral=True)

@bot.tree.command(name="ban", description="Banea a un usuario del servidor.")
@app_commands.checks.has_permissions(ban_members=True) 
async def ban_slash(interaction: discord.Interaction, miembro: discord.Member, razon: str = "No especificada"):
    if miembro == interaction.user:
        await interaction.response.send_message("No puedes banearte a ti mismo.", ephemeral=True) 
        return

    try:
        await miembro.ban(reason=razon)
        await interaction.response.send_message(f"🔨 **{miembro.display_name}** ha sido baneado. Razón: *{razon}*.", ephemeral=True) 
        await send_log_embed(interaction.guild_id, discord.Embed(
            title="🔨 Usuario Baneado", description=f"**{miembro.name}** ha sido baneado.", color=0x800080
        ).add_field(name="Moderador", value=interaction.user.mention).add_field(name="Razón", value=razon).set_footer(text=f"ID: {miembro.id}"))
    except discord.Forbidden:
        await interaction.response.send_message("❌ El bot no tiene permiso o el rol del usuario es más alto que el mío.", ephemeral=True) 

@bot.tree.command(name="kick", description="Expulsa (kick) a un usuario del servidor.")
@app_commands.checks.has_permissions(kick_members=True) 
async def kick_slash(interaction: discord.Interaction, miembro: discord.Member, razon: str = "No especificada"):
    if miembro == interaction.user:
        await interaction.response.send_message("No puedes expulsarte a ti mismo.", ephemeral=True) 
        return

    try:
        await miembro.kick(reason=razon)
        await interaction.response.send_message(f"👟 **{miembro.display_name}** ha sido expulsado. Razón: *{razon}*.", ephemeral=True) 
        await send_log_embed(interaction.guild_id, discord.Embed(
            title="👟 Usuario Expulsado", description=f"**{miembro.name}** ha sido expulsado.", color=0xFF6600
        ).add_field(name="Moderador", value=interaction.user.mention).add_field(name="Razón", value=razon).set_footer(text=f"ID: {miembro.id}"))
    except discord.Forbidden:
        await interaction.response.send_message("❌ El bot no tiene permiso o el rol del usuario es más alto que el mío.", ephemeral=True) 

@bot.tree.command(name="timeout", description="Mutea (aplica timeout) a un usuario por un tiempo específico (minutos).")
@app_commands.checks.has_permissions(moderate_members=True)
async def mute_slash(interaction: discord.Interaction, miembro: discord.Member, minutos: app_commands.Range[int, 1, 40320], razon: str = "No especificada"):
    duration = timedelta(minutes=minutos)
    try:
        await miembro.timeout(duration, reason=razon)
        await interaction.response.send_message(f"🔇 **{miembro.display_name}** ha sido silenciado por **{minutos} minutos**. Razón: *{razon}*.", ephemeral=True) 
        await send_log_embed(interaction.guild_id, discord.Embed(
            title="🔇 Usuario Silenciado (Timeout)", description=f"**{miembro.name}** ha sido silenciado.", color=0xFFCC00
        ).add_field(name="Moderador", value=interaction.user.mention).add_field(name="Duración", value=f"{minutos} minutos").add_field(name="Razón", value=razon).set_footer(text=f"ID: {miembro.id}"))
    except discord.Forbidden:
        await interaction.response.send_message("❌ El bot no tiene permiso o el rol del usuario es más alto que el mío.", ephemeral=True) 

@bot.tree.command(name="untimeout", description="Quita el timeout (silencio) a un usuario.")
@app_commands.checks.has_permissions(moderate_members=True)
async def untimeout_slash(interaction: discord.Interaction, miembro: discord.Member, razon: str = "No especificada"):
    try:
        await miembro.timeout(None, reason=razon) 
        await interaction.response.send_message(f"🔊 **{miembro.display_name}** ha sido des-silenciado. Razón: *{razon}*.", ephemeral=True) 
        await send_log_embed(interaction.guild_id, discord.Embed(
            title="🔊 Silencio Removido", description=f"**{miembro.name}** ha sido des-silenciado.", color=0x00FF00
        ).add_field(name="Moderador", value=interaction.user.mention).set_footer(text=f"ID: {miembro.id}"))
    except discord.Forbidden:
        await interaction.response.send_message("❌ El bot no tiene permiso para hacer eso.", ephemeral=True) 

@bot.tree.command(name="warn", description="Envía un aviso (advertencia) privado a un usuario.")
@app_commands.checks.has_permissions(kick_members=True)
async def warn_slash(interaction: discord.Interaction, miembro: discord.Member, razon: str):
    try:
        embed = discord.Embed(title="⚠️ Advertencia de Moderación", description=f"Has recibido una advertencia en el servidor **{interaction.guild.name}**.", color=0xFFEE00)
        embed.add_field(name="Razón", value=razon, inline=False)
        await miembro.send(embed=embed)
        await interaction.response.send_message(f"🔔 Advertencia enviada por DM a **{miembro.display_name}**. Razón: *{razon}*.", ephemeral=True) 
        await send_log_embed(interaction.guild_id, discord.Embed(
            title="🔔 Advertencia Enviada", description=f"**{miembro.name}** recibió una advertencia por DM.", color=0xFFEE00
        ).add_field(name="Moderador", value=interaction.user.mention).add_field(name="Razón", value=razon).set_footer(text=f"ID: {miembro.id}"))
    except discord.Forbidden:
        await interaction.response.send_message(f"❌ No pude enviar la advertencia a **{miembro.display_name}** (DM bloqueados).", ephemeral=True) 


# --- COMANDOS PÚBLICOS (ephemeral=False) ---

@bot.tree.command(name="userinfo", description="Muestra información detallada sobre un usuario.")
@app_commands.checks.has_permissions(manage_nicknames=True)
async def userinfo_slash(interaction: discord.Interaction, miembro: discord.Member = None):
    target = miembro or interaction.user
    joined_at = target.joined_at.strftime("%d/%m/%Y, %H:%M:%S") if target.joined_at else "N/A"
    created_at = target.created_at.strftime("%d/%m/%Y, %H:%M:%S")
    roles = [role.mention for role in target.roles if role.name != "@everyone"]
    roles_display = ", ".join(roles) if roles else "No tiene roles."

    embed = discord.Embed(title=f"👤 Información de Usuario: {target.display_name}", description=f"ID: `{target.id}`", color=target.color)
    embed.set_thumbnail(url=target.display_avatar.url)
    embed.add_field(name="🚪 Se unió al Servidor", value=joined_at, inline=True)
    embed.add_field(name="🗓️ Cuenta Creada", value=created_at, inline=True)
    embed.add_field(name="🚀 Es Bot", value="✅ Sí" if target.bot else "❌ No", inline=True)
    embed.add_field(name=f"🛡️ Roles ({len(roles)})", value=roles_display, inline=False)

    await interaction.response.send_message(embed=embed, ephemeral=False) 

@bot.tree.command(name="ping", description="Muestra la latencia del bot.")
async def ping_slash(interaction: discord.Interaction):
    latency_ms = round(bot.latency * 1000)
    await interaction.response.send_message(f"Pong! 🏓 **{latency_ms}ms**", ephemeral=False) 

# Manejo de errores de comandos (Visibilidad privada para errores)
@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error: app_commands.AppCommandError):
    if interaction.response.is_done():
        send_func = interaction.followup.send
    else:
        send_func = interaction.response.send_message

    # Todos los mensajes de error serán privados
    if isinstance(error, app_commands.MissingPermissions):
        await send_func("🚫 **ERROR DE PERMISOS:** No tienes los permisos necesarios para usar este comando.", ephemeral=True)
    elif isinstance(error, app_commands.BotMissingPermissions):
        await send_func("❌ **ERROR DEL BOT:** El bot no tiene los permisos necesarios para ejecutar esta acción.", ephemeral=True)
    elif isinstance(error, app_commands.CommandOnCooldown):
        await send_func(f"⏳ **EN ESPERA:** Este comando está en enfriamiento. Intenta de nuevo en {round(error.retry_after, 1)} segundos.", ephemeral=True)
    else:
        print(f"Error inesperado en comando /: {error}")
        await send_func(f"Ocurrió un error inesperado: `{type(error).__name__}`", ephemeral=True)


# =================================================================
# 6. SISTEMA DE REGISTRO (LOGS), BIENVENIDA Y COUNTING
# =================================================================

# -----------------------------------------------------------------
# A) LOGS DE MENSAJES (INCLUYE BOTS Y WEBHOOKS)
# -----------------------------------------------------------------

@bot.event
async def on_message_delete(message):
    if not message.guild: return

    author_name = f"WEBHOOK: {message.author.name}" if message.webhook_id else message.author.display_name

    embed = discord.Embed(title="🗑️ Mensaje Eliminado", description=f"**Canal:** {message.channel.mention}", color=0xFF0000)
    embed.set_author(name=author_name, icon_url=message.author.display_avatar.url)

    content = message.content
    if content:
        embed.add_field(name="Contenido", value=content[:1000] + ('...' if len(content) > 1000 else ''), inline=False)
    else:
         embed.add_field(name="Contenido", value="*Mensaje sin texto (Embed o archivo).*", inline=False)

    if message.author.bot:
        embed.add_field(name="Tipo de Autor", value="🤖 Bot/Webhook", inline=True)

    embed.set_footer(text=f"Autor ID: {message.author.id} | Mensaje ID: {message.id}")
    await send_log_embed(message.guild.id, embed)


@bot.event
async def on_message_edit(before, after):
    if before.content == after.content or not before.guild: return
    if not before.author: return 

    author_name = f"WEBHOOK: {before.author.name}" if before.webhook_id else before.author.display_name

    embed = discord.Embed(title="📝 Mensaje Editado", description=f"**Canal:** {before.channel.mention} | [Saltar al Mensaje]({after.jump_url})", color=0x00A0FF)
    embed.set_author(name=author_name, icon_url=before.author.display_avatar.url)
    embed.add_field(name="Antes", value=before.content[:500] + ('...' if len(before.content) > 500 else ''), inline=False)
    embed.add_field(name="Después", value=after.content[:500] + ('...' if len(after.content) > 500 else ''), inline=False)

    if before.author.bot:
        embed.add_field(name="Tipo de Autor", value="🤖 Bot/Webhook", inline=True)

    embed.set_footer(text=f"Autor ID: {before.author.id} | Mensaje ID: {before.id}")
    await send_log_embed(before.guild.id, embed)


# -----------------------------------------------------------------
# B) BIENVENIDA Y DESPEDIDA (Miembros) - FORMATO Koya
# -----------------------------------------------------------------

@bot.event
async def on_member_join(member):
    # 1. Log de Seguridad (privado)
    embed_log = discord.Embed(title="➕ Miembro Unido (Log)", description=f"**{member.mention}** se ha unido al servidor.", color=0x4CFF33)
    embed_log.set_author(name=member.display_name, icon_url=member.display_avatar.url)
    embed_log.add_field(name="Cuenta Creada", value=f"<t:{int(member.created_at.timestamp())}:R>", inline=False)
    embed_log.set_footer(text=f"ID: {member.id} | Total de Miembros: {len(member.guild.members)}")
    await send_log_embed(member.guild.id, embed_log)

    # 2. Mensaje de Bienvenida (público/Roblox) - AJUSTADO AL FORMATO SOLICITADO
    channel_id = get_welcome_channel_id(member.guild.id)
    if channel_id:
        channel = member.guild.get_channel(int(channel_id))
        if channel:

            # El embed contendrá la imagen de fondo y el avatar del usuario como thumbnail
            welcome_embed = discord.Embed(
                title=f"🎉 BIENVENIDO/A {member.display_name.upper()}", # Título con el nombre de usuario
                description="A STARLAND RP",  # Descripción debajo del título
                color=0x4CFF33 
            )

            # El avatar del usuario va como el thumbnail (círculo superior)
            welcome_embed.set_thumbnail(url=member.display_avatar.url) 

            # La imagen grande (ruedas de la fortuna) va como la imagen principal del embed
            if WELCOME_IMAGE_URL != "URL_DE_LA_IMAGEN_DE_LAS_RUEDAS_DE_LA_FORTUNA_AQUI":
                welcome_embed.set_image(url=WELCOME_IMAGE_URL) 

            # Campos adicionales
            welcome_embed.add_field(name="⭐ Eres el miembro número:", value=f"**{len(member.guild.members)}**", inline=True)
            welcome_embed.add_field(name="📜 ¡Importante!", value="Pasa por el canal de reglas para empezar. ¡A disfrutar del RP!", inline=False)

            await channel.send(f"¡Hola {member.mention}! Te damos la bienvenida a nuestro servidor de Roleplay Hispanohablante. ¡Pásalo genial! 😉", embed=welcome_embed)



@bot.event
async def on_member_remove(member):
    # 1. Log de Seguridad (privado)
    embed = discord.Embed(title="➖ Miembro Abandonó (Log)", description=f"**{member.name}** ha abandonado o ha sido expulsado.", color=0xFF3333)
    embed.set_author(name=member.display_name, icon_url=member.display_avatar.url)
    embed.set_footer(text=f"ID: {member.id}")
    await send_log_embed(member.guild.id, embed)

    # 2. Mensaje de Despedida (público)
    channel_id = get_welcome_channel_id(member.guild.id)
    if channel_id:
        channel = member.guild.get_channel(int(channel_id))
        if channel:
            farewell_embed = discord.Embed(title="👋 ¡ADIÓS, VAQUERO/A!", description=f"**{member.name}** ha abandonado la galaxia de Starland. ¡Esperamos verte pronto!", color=0xFF3333)
            await channel.send(embed=farewell_embed)


@bot.event
async def on_member_update(before, after):
    # LOGS de cambios en miembros (roles, apodo, timeout)
    changes = []

    if before.nick != after.nick:
        changes.append(f"**Apodo:** `{before.nick or 'Ninguno'}` -> `{after.nick or 'Ninguno'}`")

    if before.roles != after.roles:
        added_roles = [r.mention for r in (set(after.roles) - set(before.roles)) if r.name != "@everyone"]
        removed_roles = [r.mention for r in (set(before.roles) - set(after.roles)) if r.name != "@everyone"]
        if added_roles: changes.append(f"**Roles Añadidos:** {', '.join(added_roles)}")
        if removed_roles: changes.append(f"**Roles Eliminados:** {', '.join(removed_roles)}")

    if before.timed_out_until != after.timed_out_until:
        if after.timed_out_until:
            changes.append(f"**Silenciado hasta:** <t:{int(after.timed_out_until.timestamp())}:F>")
        else:
            changes.append("**Silencio:** Eliminado")

    if changes:
        embed = discord.Embed(title="👤 Miembro Actualizado", description=f"**Miembro:** {after.mention}\n" + '\n'.join(changes), color=0x9900FF)
        embed.set_author(name=after.display_name, icon_url=after.display_avatar.url)
        embed.set_footer(text=f"ID: {after.id}")
        await send_log_embed(after.guild.id, embed)


# -----------------------------------------------------------------
# C) LOGS DE MODERACIÓN, ROLES Y CANALES (Se mantienen igual)
# -----------------------------------------------------------------

@bot.event
async def on_member_ban(guild, user):
    embed = discord.Embed(title="🔨 Usuario Baneado (Log)", description=f"El usuario **{user.name}** ha sido baneado del servidor.", color=0x800080)
    embed.set_author(name=user.name, icon_url=user.display_avatar.url)
    embed.set_footer(text=f"ID de Usuario: {user.id}")
    await send_log_embed(guild.id, embed)

@bot.event
async def on_member_unban(guild, user):
    embed = discord.Embed(title="🔓 Usuario Desbaneado (Log)", description=f"El usuario **{user.name}** ha sido desbaneado del servidor.", color=0x00FF00)
    embed.set_author(name=user.name, icon_url=user.display_avatar.url)
    embed.set_footer(text=f"ID de Usuario: {user.id}")
    await send_log_embed(guild.id, embed)

@bot.event
async def on_guild_channel_create(channel):
    if not channel.guild: return
    embed = discord.Embed(title="🆕 Canal Creado", description=f"El canal **{channel.name}** ({channel.mention}) ha sido creado.", color=0x00FFC0)
    embed.add_field(name="Tipo", value=str(channel.type).capitalize(), inline=True)
    embed.set_footer(text=f"ID: {channel.id}")
    await send_log_embed(channel.guild.id, embed)

@bot.event
async def on_guild_channel_delete(channel):
    if not channel.guild: return
    embed = discord.Embed(title="❌ Canal Eliminado", description=f"El canal **#{channel.name}** ha sido eliminado.", color=0xFF7700)
    embed.add_field(name="Tipo", value=str(channel.type).capitalize(), inline=True)
    embed.set_footer(text=f"ID: {channel.id}")
    await send_log_embed(channel.guild.id, embed)

@bot.event
async def on_guild_role_create(role):
    if not role.guild: return
    embed = discord.Embed(title="🛡️ Rol Creado", description=f"El rol **{role.mention}** ha sido creado.", color=role.color if role.color != discord.Color.default() else 0xCCCCCC)
    embed.set_footer(text=f"ID: {role.id}")
    await send_log_embed(role.guild.id, embed)

@bot.event
async def on_guild_role_delete(role):
    if not role.guild: return
    embed = discord.Embed(title="🗑️ Rol Eliminado", description=f"El rol **{role.name}** ha sido eliminado.", color=0x444444)
    embed.set_footer(text=f"ID: {role.id}")
    await send_log_embed(role.guild.id, embed)


# -----------------------------------------------------------------
# D) LÓGICA DE COUNTING (ACTUALIZADO CON REGLAS DE RUINADO Y HITO 100)
# -----------------------------------------------------------------

@bot.event
async def on_message(message):
    # Ignora comandos de barra (ya los gestiona la librería)
    if message.content.startswith('/'): 
        await bot.process_commands(message)
        return

    # 1. Filtro BÁSICO de mensajes
    if not message.guild or message.author.bot: 
        await bot.process_commands(message)
        return

    guild_id = str(message.guild.id)
    counting_channel_id = get_counting_channel_id(guild_id)

    # Verifica si estamos en el canal de counting
    if str(message.channel.id) == counting_channel_id:

        # Obtener el estado actual
        state = get_counting_state(guild_id)
        next_number = state["next_number"]
        last_user_id = state["last_user_id"]

        # 2. Intentar obtener el número del mensaje
        try:
            # Intentamos convertir el contenido a un entero (solo el primer elemento)
            current_count = int(message.content.split()[0]) 
        except ValueError:
            # Si no es un número, lo ignoramos, pero no hacemos nada más
            await bot.process_commands(message)
            return

        # --- REGLA 1: No contar dos veces seguidas (Ruined it en español y permanente) ---
        if message.author.id == last_user_id:
            try:
                await message.add_reaction("❌")
                # Mensaje de error permanente
                await message.channel.send(
                    f"❌ **¡Has arruinado la cuenta!** {message.author.mention}, no puedes contar dos veces seguidas. El contador se ha **RESETEADO a 1**. El próximo número es **1**."
                )

                # Reseteamos el estado
                config['counting_state'][guild_id] = {"next_number": 1, "last_user_id": None}
                save_config(config)

            except discord.Forbidden:
                print("Error: No tengo permisos para añadir reacciones o enviar mensajes en el canal de counting.")
            await bot.process_commands(message)
            return

        # --- REGLA 2: Número incorrecto (Ruined it en español y permanente) ---
        if current_count != next_number:
            try:
                await message.add_reaction("❌")
                # Mensaje de error permanente
                await message.channel.send(
                    f"❌ **¡Has arruinado la cuenta!** Número incorrecto, el próximo número era **{next_number}**. El contador se ha **RESETEADO a 1**. El próximo número es **1**."
                )

                # Reseteamos el estado
                config['counting_state'][guild_id] = {"next_number": 1, "last_user_id": None}
                save_config(config)

            except discord.Forbidden:
                print("Error: No tengo permisos para añadir reacciones o enviar mensajes en el canal de counting.")
            await bot.process_commands(message)
            return

        # --- REGLA 3: ¡CONTEO CORRECTO! ---
        if current_count == next_number:
            try:
                await message.add_reaction("✅") # La reacción ✅ se queda permanentemente

                # Hito 100
                if current_count == 100:
                    await message.add_reaction("💯")

                # Actualizar el estado
                config['counting_state'][guild_id]["next_number"] = next_number + 1
                config['counting_state'][guild_id]["last_user_id"] = message.author.id
                save_config(config)

            except discord.Forbidden:
                print("Error: No tengo permisos para añadir reacciones.")
            await bot.process_commands(message)
            return

    # Si no es el canal de counting, procesamos otros comandos
    await bot.process_commands(message)


# =================================================================
# 7. INICIAR EL BOT
# =================================================================

if TOKEN:
    keep_alive() # <--- ¡CLAVE! Esto inicia el servidor Flask para mantener el bot 24/7
    try:
        bot.run(TOKEN)
    except discord.errors.LoginFailure:
        print("❌ ERROR DE LOGIN: El token de Discord es inválido o el bot fue deshabilitado.")
else:
    print("❌ ERROR: No se encontró el TOKEN de Discord. Revisa la pestaña 'Secrets' en Replit.")