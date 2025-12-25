import discord
from discord.ext import commands
import requests
from datetime import datetime, timedelta
import locale

try:
    locale.setlocale(locale.LC_TIME, 'th_TH.UTF-8')
except:
    pass

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

token = "MTQ1MzY4ODM2ODA3MTQ0NjcwNA.Geu5R4.YS_jvPcQ_BKD27A-Gy3qewREJNDzKh1xVO3IUA"

@bot.event
async def on_ready():
    await bot.change_presence(activity=discord.Streaming(
        name="!rb (ชื่อใน Roblox) เพื่อดูสถานะบัญชี", url="https://www.twitch.tv/IKGA"))
    print(f'บอทออนไลน์แล้ว: {bot.user}')

@bot.command()
async def rb(ctx, username):
    res = requests.post(
        "https://users.roblox.com/v1/usernames/users",
        json={"usernames": [username]}
    ).json()

    if not res["data"]:
        await ctx.reply("# **❌ ไม่พบผู้ใช้ Roblox คนนี้**")
        return

    user = res["data"][0]
    user_id = user["id"]

    profile = requests.get(f"https://users.roblox.com/v1/users/{user_id}").json()

    presence = requests.post(
        "https://presence.roblox.com/v1/presence/users",
        json={"userIds": [user_id]}
    ).json()
    user_presence = presence["userPresences"][0]
    user_status = user_presence["userPresenceType"] 

    status_text = {
        0: "🔴 ออฟไลน์",
        1: "🟢 ออนไลน์",
        2: "🎮 เล่นเกมอยู่"
    }.get(user_status, "❓ ไม่ทราบสถานะ")

    friends = requests.get(f"https://friends.roblox.com/v1/users/{user_id}/friends/count").json().get("count", 0)
    followers = requests.get(f"https://friends.roblox.com/v1/users/{user_id}/followers/count").json().get("count", 0)
    following = requests.get(f"https://friends.roblox.com/v1/users/{user_id}/followings/count").json().get("count", 0)

    created = datetime.fromisoformat(profile["created"][:-1]) + timedelta(hours=7)
    age_days = (datetime.now() - created).days
    created_str = created.strftime("%-d %B %Y เวลา %H:%M")

    description = profile.get("description", "").strip()
    if not description:
        description = "( ไม่มีคำอธิบาย )"

    thumbnail = requests.get(
        f"https://thumbnails.roblox.com/v1/users/avatar?userIds={user_id}&size=720x720&format=Png&isCircular=false"
    ).json()
    avatar_url = thumbnail["data"][0]["imageUrl"]

    embed = discord.Embed(
        title=f"📊 Roblox Profile: {profile['displayName']}",
        color=0x00bfff
    )
    embed.add_field(name="`👤 Username`", value=f"`{profile['name']}`", inline=True)
    embed.add_field(name="`📛 Display Name`", value=f"`{profile['displayName']}`", inline=True)
    embed.add_field(name="`🕓 สมัครเมื่อ`", value=f"`{created_str}`", inline=True)
    embed.add_field(name="`📅 อายุบัญชี`", value=f"`{age_days} วัน`", inline=True)
    embed.add_field(name="`👥 เพื่อน`", value=f"`{friends}`", inline=True)
    embed.add_field(name="`📢 ติดตาม`", value=f"`{followers}`", inline=True)
    embed.add_field(name="`🔍 กำลังติดตาม`", value=f"`{following}`", inline=True)
    embed.add_field(name="`📝 คำอธิบาย`", value=f"`{description}`", inline=True)
    embed.add_field(name="`📶 สถานะบัญชี`", value=f"`{status_text}`", inline=True)
    embed.add_field(name="`🔗 ลิงก์โปรไฟล์`", value=f"[ดูใน Roblox](https://www.roblox.com/users/{user_id}/profile)", inline=False)
    embed.set_image(url=avatar_url)
    embed.set_footer(text=f"ข้อมูลบัญชี Roblox ล่าสุด: {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    await ctx.reply(embed=embed)
    
bot.run(token)
