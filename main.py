import discord
from discord.ext import commands, tasks
from discord.ui import Button, View, Modal, TextInput, Select
import asyncio
import json
import os
from datetime import datetime, timedelta
import re

# Bot setup
intents = discord.Intents.all()
bot = commands.Bot(command_prefix='!', intents=intents)

# Data storage
DATA_FILE = 'bot_data.json'

# Default data structure
default_data = {
    'reklam': {'text': '', 'role_id': None, 'channel_id': None},
    'welcome': {'text': '', 'image_url': '', 'channel_id': None, 'language': 'english'},
    'boost': {'text': '', 'image_url': '', 'channel_id': None},
    'invite': {'text': '', 'image_url': '', 'channel_id': None},
    'link': {'text': '', 'channel_id': None},
    'rules': {'text': '', 'role_id': None, 'channel_id': None},
    'staff_daily': {'text': '', 'channel_id': None},
    'ticket': {'channel_id': None, 'log_channel_id': None},
    'staff_apply': {'channel_id': None, 'log_channel_id': None},
    'staff_done': {'channel_id': None},
    'all_log': {'channel_id': None},
    'islam': {'text': '', 'channel_id': None},
    'perks': {'text': '', 'channel_id': None},
    'reaction_roles': {},
    'staff_list': [],
    'giveaways': {},
    'tag_response': '',
    'reklam_response': '',
    'link_response': '',
    'afk_users': {}
}

# Load data
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return default_data.copy()

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=4)

data = load_data()

# Language translations
translations = {
    'english': {
        'welcome': 'Welcome',
        'boost': 'Boost',
        'invite': 'Invite',
        'rules': 'Rules',
        'staff_daily': 'Staff Daily',
        'ticket': 'Ticket',
        'apply': 'Apply',
        'submit': 'Submit',
        'done': 'Done',
        'thank_you': 'Thank you for completing your daily!',
        'perks': 'Perks',
        'islam': 'Islamic Content',
        'reklam': 'Advertisement',
        'link': 'Link',
        'tag': 'Tag'
    },
    'sorani': {
        'welcome': 'بەخێربێیت',
        'boost': 'بووست',
        'invite': 'بانگێشت',
        'rules': 'یاساکان',
        'staff_daily': 'ئەرکی ستاف',
        'ticket': 'تیکەت',
        'apply': 'داواکاری',
        'submit': 'ناردن',
        'done': 'تەواو',
        'thank_you': 'سوپاس بۆ تەواوکردنی ئەرکی ڕۆژانە!',
        'perks': 'پێرکەکان',
        'islam': 'بابەتی ئیسلامی',
        'reklam': 'ڕیکلام',
        'link': 'لینک',
        'tag': 'تەگ'
    }
}

# Helper Functions
async def send_embed_with_buttons(ctx, title, description, buttons, color=discord.Color.blue()):
    embed = discord.Embed(title=title, description=description, color=color)
    view = discord.ui.View()
    for button_data in buttons:
        button = discord.ui.Button(
            label=button_data['label'],
            style=getattr(discord.ButtonStyle, button_data.get('style', 'primary')),
            custom_id=button_data.get('custom_id')
        )
        if button_data.get('url'):
            button.url = button_data['url']
        view.add_item(button)
    await ctx.send(embed=embed, view=view)

# Modal for text editing
class TextEditModal(Modal):
    def __init__(self, title, label, default_value='', placeholder=''):
        super().__init__(title=title)
        self.text_input = TextInput(
            label=label,
            default=default_value,
            placeholder=placeholder,
            style=discord.TextStyle.paragraph
        )
        self.add_item(self.text_input)

# Buttons and Views
class ReklamView(View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @discord.ui.button(label='Edit Text', style=discord.ButtonStyle.primary)
    async def edit_text(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = TextEditModal('Edit Advertisement Text', 'Enter advertisement text:', data['reklam']['text'])
        await interaction.response.send_modal(modal)
        await modal.wait()
        data['reklam']['text'] = modal.text_input.value
        data['reklam']['channel_id'] = interaction.channel.id
        save_data(data)
        await interaction.followup.send('Advertisement text updated!', ephemeral=True)
    
    @discord.ui.button(label='Pick Role', style=discord.ButtonStyle.secondary)
    async def pick_role(self, interaction: discord.Interaction, button: discord.ui.Button):
        roles = [role for role in interaction.guild.roles if not role.is_default()]
        select = discord.ui.Select(
            placeholder='Choose a role to mention',
            options=[
                discord.SelectOption(label=role.name, value=str(role.id))
                for role in roles[:25]
            ]
        )
        async def select_callback(select_interaction):
            data['reklam']['role_id'] = int(select.values[0])
            save_data(data)
            await select_interaction.response.send_message('Role selected!', ephemeral=True)
        
        select.callback = select_callback
        view = discord.ui.View()
        view.add_item(select)
        await interaction.response.send_message('Select a role:', view=view, ephemeral=True)

class WelcomeView(View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @discord.ui.button(label='Edit Text', style=discord.ButtonStyle.primary)
    async def edit_text(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = TextEditModal(
            'Edit Welcome Text',
            'Welcome message (use {user}, {invite.user}, {account.age}):',
            data['welcome']['text']
        )
        await interaction.response.send_modal(modal)
        await modal.wait()
        data['welcome']['text'] = modal.text_input.value
        data['welcome']['channel_id'] = interaction.channel.id
        save_data(data)
        await interaction.followup.send('Welcome text updated!', ephemeral=True)
    
    @discord.ui.button(label='Edit Image', style=discord.ButtonStyle.secondary)
    async def edit_image(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = TextEditModal('Edit Welcome Image', 'Enter image URL:', data['welcome']['image_url'])
        await interaction.response.send_modal(modal)
        await modal.wait()
        data['welcome']['image_url'] = modal.text_input.value
        save_data(data)
        await interaction.followup.send('Welcome image updated!', ephemeral=True)
    
    @discord.ui.button(label='Choose Language', style=discord.ButtonStyle.success)
    async def choose_language(self, interaction: discord.Interaction, button: discord.ui.Button):
        select = discord.ui.Select(
            placeholder='Choose language',
            options=[
                discord.SelectOption(label='English', value='english'),
                discord.SelectOption(label='Sorani (کوردی)', value='sorani')
            ]
        )
        async def select_callback(select_interaction):
            data['welcome']['language'] = select.values[0]
            save_data(data)
            await select_interaction.response.send_message(f'Language set to {select.values[0]}!', ephemeral=True)
        
        select.callback = select_callback
        view = discord.ui.View()
        view.add_item(select)
        await interaction.response.send_message('Select language:', view=view, ephemeral=True)

class SimpleEditView(View):
    def __init__(self, data_key, title, label, has_image=False):
        super().__init__(timeout=None)
        self.data_key = data_key
        self.title = title
        self.label = label
        self.has_image = has_image
    
    @discord.ui.button(label='Edit Text', style=discord.ButtonStyle.primary)
    async def edit_text(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = TextEditModal(
            f'Edit {self.title} Text',
            self.label,
            data[self.data_key]['text']
        )
        await interaction.response.send_modal(modal)
        await modal.wait()
        data[self.data_key]['text'] = modal.text_input.value
        data[self.data_key]['channel_id'] = interaction.channel.id
        save_data(data)
        await interaction.followup.send(f'{self.title} text updated!', ephemeral=True)
    
    @discord.ui.button(label='Edit Image', style=discord.ButtonStyle.secondary)
    async def edit_image(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self.has_image:
            await interaction.response.send_message('This command doesn\'t support images.', ephemeral=True)
            return
        modal = TextEditModal(
            f'Edit {self.title} Image',
            'Enter image URL:',
            data[self.data_key]['image_url']
        )
        await interaction.response.send_modal(modal)
        await modal.wait()
        data[self.data_key]['image_url'] = modal.text_input.value
        save_data(data)
        await interaction.followup.send(f'{self.title} image updated!', ephemeral=True)

class TicketView(View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @discord.ui.button(label='Submit Ticket', style=discord.ButtonStyle.primary)
    async def submit_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = TextEditModal('Submit Ticket', 'Describe your issue:')
        await interaction.response.send_modal(modal)
        await modal.wait()
        
        ticket_channel = interaction.guild.get_channel(data['ticket']['channel_id'])
        if ticket_channel:
            embed = discord.Embed(
                title='New Ticket',
                description=f'From: {interaction.user.mention}\n\n{modal.text_input.value}',
                color=discord.Color.blue()
            )
            await ticket_channel.send(embed=embed)
        
        await interaction.followup.send('Ticket submitted!', ephemeral=True)
    
    @discord.ui.button(label='Staff Apply', style=discord.ButtonStyle.secondary)
    async def staff_apply(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = TextEditModal('Staff Application', 'Why do you want to be staff?')
        await interaction.response.send_modal(modal)
        await modal.wait()
        
        apply_channel = interaction.guild.get_channel(data['staff_apply']['channel_id'])
        if apply_channel:
            embed = discord.Embed(
                title='Staff Application',
                description=f'Applicant: {interaction.user.mention}\n\n{modal.text_input.value}',
                color=discord.Color.green()
            )
            await apply_channel.send(embed=embed)
        
        await interaction.followup.send('Application submitted!', ephemeral=True)

# Commands
@bot.command(name='setreklampanel')
async def set_reklam_panel(ctx):
    view = ReklamView()
    embed = discord.Embed(
        title='Advertisement Panel',
        description='Setup your advertisement message and role mention.',
        color=discord.Color.blue()
    )
    await ctx.send(embed=embed, view=view)

@bot.command(name='help')
async def help_command(ctx):
    embed = discord.Embed(
        title='Bot Commands',
        description='Here are all available commands:',
        color=discord.Color.green()
    )
    commands_list = [
        '`!setreklampanel` - Setup advertisement',
        '`!help` - Show this help menu',
        '`!panel` - Show all panels',
        '`!invitepanel` - Setup invite panel',
        '`!setinvite` - Setup invite message',
        '`!welcomepanel` - Show welcome panel',
        '`!setwelcome` - Setup welcome message',
        '`!boostpanel` - Show boost panel',
        '`!setboost` - Setup boost message',
        '`!setlink` - Setup link',
        '`!setrule` - Setup rules',
        '`!rulepanel` - Show rules panel',
        '`!afk` - Set AFK status',
        '`!setstaffdaily` - Setup staff daily',
        '`!setstaffpanel` - Show staff panel',
        '`!perkpanel` - Show perks panel',
        '`!setperk` - Setup perks',
        '`!setreactionrole` - Setup reaction roles',
        '`!reactionpanel` - Show reaction roles',
        '`!setstaffdone` - Setup staff done',
        '`!staffdonepanel` - Show staff done panel',
        '`!giverole` - Give a role',
        '`!takerole` - Take a role',
        '`!clear` - Clear messages',
        '`!kick` - Kick a member',
        '`!ban` - Ban a member',
        '`!timeout` - Timeout a member',
        '`!settag` - Setup tag response',
        '`!gcreate` - Create a giveaway',
        '`!stafflist` - Show staff list',
        '`!setticket` - Setup ticket system',
        '`!ticketpanel` - Show ticket panel',
        '`!ticketlog` - Setup ticket log',
        '`!staffapplylog` - Setup staff apply log',
        '`!setalllog` - Setup all logs',
        '`!testwelcome` - Test welcome message',
        '`!testboost` - Test boost message',
        '`!testinvite` - Test invite message',
        '`!setislam` - Setup Islamic content',
        '`!islampanel` - Show Islamic panel'
    ]
    embed.add_field(name='Commands', value='\n'.join(commands_list), inline=False)
    await ctx.send(embed=embed)

@bot.command(name='panel')
async def panel_command(ctx):
    embed = discord.Embed(
        title='Panel Commands',
        description='Here are all panel commands:',
        color=discord.Color.purple()
    )
    panels = [
        '`!setreklampanel` - Advertisement panel',
        '`!invitepanel` - Invite panel',
        '`!welcomepanel` - Welcome panel',
        '`!boostpanel` - Boost panel',
        '`!rulepanel` - Rules panel',
        '`!setstaffpanel` - Staff panel',
        '`!perkpanel` - Perks panel',
        '`!reactionpanel` - Reaction roles panel',
        '`!staffdonepanel` - Staff done panel',
        '`!ticketpanel` - Ticket panel',
        '`!islampanel` - Islamic panel'
    ]
    embed.add_field(name='Panels', value='\n'.join(panels), inline=False)
    await ctx.send(embed=embed)

# Welcome commands
@bot.command(name='setwelcome')
async def set_welcome(ctx):
    view = WelcomeView()
    embed = discord.Embed(
        title='Welcome Setup',
        description='Setup your welcome message with text, image, and language.',
        color=discord.Color.blue()
    )
    await ctx.send(embed=embed, view=view)

@bot.command(name='welcomepanel')
async def welcome_panel(ctx):
    welcome_data = data['welcome']
    lang = translations.get(welcome_data.get('language', 'english'), translations['english'])
    
    embed = discord.Embed(
        title=f'{lang["welcome"]} Panel',
        description=welcome_data['text'] or 'Welcome message not set',
        color=discord.Color.green()
    )
    if welcome_data['image_url']:
        embed.set_image(url=welcome_data['image_url'])
    await ctx.send(embed=embed)

# Similar commands for boost, invite, etc.
@bot.command(name='setboost')
async def set_boost(ctx):
    view = SimpleEditView('boost', 'Boost', 'Enter boost message:', True)
    embed = discord.Embed(
        title='Boost Setup',
        description='Setup your boost message with text and image.',
        color=discord.Color.gold()
    )
    await ctx.send(embed=embed, view=view)

@bot.command(name='boostpanel')
async def boost_panel(ctx):
    boost_data = data['boost']
    embed = discord.Embed(
        title='Boost Panel',
        description=boost_data['text'] or 'Boost message not set',
        color=discord.Color.gold()
    )
    if boost_data['image_url']:
        embed.set_image(url=boost_data['image_url'])
    await ctx.send(embed=embed)

@bot.command(name='setinvite')
async def set_invite(ctx):
    view = SimpleEditView('invite', 'Invite', 'Enter invite message:', True)
    embed = discord.Embed(
        title='Invite Setup',
        description='Setup your invite message with text and image.',
        color=discord.Color.green()
    )
    await ctx.send(embed=embed, view=view)

@bot.command(name='invitepanel')
async def invite_panel(ctx):
    invite_data = data['invite']
    embed = discord.Embed(
        title='Invite Panel',
        description=invite_data['text'] or 'Invite message not set',
        color=discord.Color.green()
    )
    if invite_data['image_url']:
        embed.set_image(url=invite_data['image_url'])
    await ctx.send(embed=embed)

@bot.command(name='setlink')
async def set_link(ctx):
    view = SimpleEditView('link', 'Link', 'Enter link URL:', False)
    embed = discord.Embed(
        title='Link Setup',
        description='Setup a link for your server.',
        color=discord.Color.blue()
    )
    await ctx.send(embed=embed, view=view)

@bot.command(name='setrule')
async def set_rule(ctx):
    view = SimpleEditView('rules', 'Rules', 'Enter rules:', False)
    embed = discord.Embed(
        title='Rules Setup',
        description='Setup server rules.',
        color=discord.Color.red()
    )
    await ctx.send(embed=embed, view=view)

@bot.command(name='rulepanel')
async def rule_panel(ctx):
    rules_data = data['rules']
    embed = discord.Embed(
        title='Server Rules',
        description=rules_data['text'] or 'Rules not set',
        color=discord.Color.red()
    )
    await ctx.send(embed=embed)

# Staff commands
@bot.command(name='setstaffdaily')
async def set_staff_daily(ctx):
    view = SimpleEditView('staff_daily', 'Staff Daily', 'Enter daily task:', False)
    embed = discord.Embed(
        title='Staff Daily Setup',
        description='Setup daily staff tasks.',
        color=discord.Color.blue()
    )
    await ctx.send(embed=embed, view=view)

@bot.command(name='setstaffpanel')
async def set_staff_panel(ctx):
    staff_data = data['staff_daily']
    embed = discord.Embed(
        title='Staff Panel',
        description=staff_data['text'] or 'Staff tasks not set',
        color=discord.Color.blue()
    )
    await ctx.send(embed=embed)

@bot.command(name='setstaffdone')
async def set_staff_done(ctx):
    view = SimpleEditView('staff_done', 'Staff Done', 'Enter completion message:', False)
    embed = discord.Embed(
        title='Staff Done Setup',
        description='Setup staff completion message.',
        color=discord.Color.green()
    )
    await ctx.send(embed=embed, view=view)

@bot.command(name='staffdonepanel')
async def staff_done_panel(ctx):
    staff_done_data = data['staff_done']
    embed = discord.Embed(
        title='Staff Done Panel',
        description=staff_done_data['text'] or 'Staff completion message not set',
        color=discord.Color.green()
    )
    await ctx.send(embed=embed)

# Ticket commands
@bot.command(name='setticket')
async def set_ticket(ctx):
    view = TicketView()
    embed = discord.Embed(
        title='Ticket Setup',
        description='Setup ticket system with submit and staff apply options.',
        color=discord.Color.blue()
    )
    await ctx.send(embed=embed, view=view)

@bot.command(name='ticketpanel')
async def ticket_panel(ctx):
    embed = discord.Embed(
        title='Ticket Panel',
        description='Use the buttons below to submit a ticket or apply for staff.',
        color=discord.Color.blue()
    )
    view = TicketView()
    await ctx.send(embed=embed, view=view)

@bot.command(name='ticketlog')
async def ticket_log(ctx):
    channel = ctx.channel
    data['ticket']['log_channel_id'] = channel.id
    save_data(data)
    await ctx.send(f'Ticket log channel set to {channel.mention}')

@bot.command(name='staffapplylog')
async def staff_apply_log(ctx):
    channel = ctx.channel
    data['staff_apply']['log_channel_id'] = channel.id
    save_data(data)
    await ctx.send(f'Staff apply log channel set to {channel.mention}')

@bot.command(name='setalllog')
async def set_all_log(ctx):
    channel = ctx.channel
    data['all_log']['channel_id'] = channel.id
    save_data(data)
    await ctx.send(f'All logs channel set to {channel.mention}')

# Moderation commands
@bot.command(name='clear')
@commands.has_permissions(manage_messages=True)
async def clear_messages(ctx, amount: int):
    if amount < 1:
        await ctx.send('Please specify a number greater than 0.')
        return
    if amount > 100:
        await ctx.send('Cannot delete more than 100 messages at once.')
        return
    await ctx.channel.purge(limit=amount + 1)
    await ctx.send(f'Deleted {amount} messages.', delete_after=5)

@bot.command(name='kick')
@commands.has_permissions(kick_members=True)
async def kick_member(ctx, member: discord.Member, *, reason=None):
    if member == ctx.author:
        await ctx.send("You can't kick yourself!")
        return
    if member.top_role >= ctx.author.top_role:
        await ctx.send("You can't kick someone with a higher or equal role!")
        return
    await member.kick(reason=reason)
    await ctx.send(f'Kicked {member.mention} for: {reason or "No reason provided"}')

@bot.command(name='ban')
@commands.has_permissions(ban_members=True)
async def ban_member(ctx, member: discord.Member, *, reason=None):
    if member == ctx.author:
        await ctx.send("You can't ban yourself!")
        return
    if member.top_role >= ctx.author.top_role:
        await ctx.send("You can't ban someone with a higher or equal role!")
        return
    await member.ban(reason=reason)
    await ctx.send(f'Banned {member.mention} for: {reason or "No reason provided"}')

@bot.command(name='timeout')
@commands.has_permissions(moderate_members=True)
async def timeout_member(ctx, member: discord.Member, duration: str, *, reason=None):
    # Parse duration (e.g., 1h, 30m, 1d)
    time_units = {'s': 1, 'm': 60, 'h': 3600, 'd': 86400}
    unit = duration[-1]
    if unit not in time_units:
        await ctx.send('Invalid duration format. Use s, m, h, or d (e.g., 30m, 1h, 1d)')
        return
    try:
        amount = int(duration[:-1])
        seconds = amount * time_units[unit]
        if seconds > 2419200:  # 28 days max
            await ctx.send('Timeout cannot exceed 28 days.')
            return
    except ValueError:
        await ctx.send('Invalid duration format.')
        return
    
    await member.timeout(timedelta(seconds=seconds), reason=reason)
    await ctx.send(f'Timed out {member.mention} for {duration} for: {reason or "No reason provided"}')

@bot.command(name='giverole')
@commands.has_permissions(manage_roles=True)
async def give_role(ctx, member: discord.Member, role: discord.Role):
    if role >= ctx.author.top_role:
        await ctx.send("You can't give a role higher than your top role!")
        return
    await member.add_roles(role)
    await ctx.send(f'Gave {role.name} to {member.mention}')

@bot.command(name='takerole')
@commands.has_permissions(manage_roles=True)
async def take_role(ctx, member: discord.Member, role: discord.Role):
    if role >= ctx.author.top_role:
        await ctx.send("You can't take a role higher than your top role!")
        return
    await member.remove_roles(role)
    await ctx.send(f'Removed {role.name} from {member.mention}')

@bot.command(name='stafflist')
async def staff_list(ctx):
    staff_roles = ['Admin', 'Moderator', 'Staff']  # Customize these
    staff_members = []
    for role_name in staff_roles:
        role = discord.utils.get(ctx.guild.roles, name=role_name)
        if role:
            for member in role.members:
                staff_members.append(f'{member.mention} - {role_name}')
    
    if staff_members:
        embed = discord.Embed(
            title='Staff List',
            description='\n'.join(staff_members),
            color=discord.Color.blue()
        )
        await ctx.send(embed=embed)
    else:
        await ctx.send('No staff members found.')

@bot.command(name='settag')
async def set_tag(ctx):
    view = SimpleEditView('tag_response', 'Tag', 'Enter tag response:', False)
    embed = discord.Embed(
        title='Tag Setup',
        description='Setup a tag response for when @tag is used.',
        color=discord.Color.blue()
    )
    await ctx.send(embed=embed, view=view)

@bot.command(name='setperk')
async def set_perk(ctx):
    view = SimpleEditView('perks', 'Perks', 'Enter perks:', False)
    embed = discord.Embed(
        title='Perks Setup',
        description='Setup server perks.',
        color=discord.Color.gold()
    )
    await ctx.send(embed=embed, view=view)

@bot.command(name='perkpanel')
async def perk_panel(ctx):
    perks_data = data['perks']
    embed = discord.Embed(
        title='Server Perks',
        description=perks_data['text'] or 'Perks not set',
        color=discord.Color.gold()
    )
    await ctx.send(embed=embed)

@bot.command(name='setislam')
async def set_islam(ctx):
    view = SimpleEditView('islam', 'Islamic', 'Enter Islamic content:', False)
    embed = discord.Embed(
        title='Islamic Content Setup',
        description='Setup Islamic content.',
        color=discord.Color.green()
    )
    await ctx.send(embed=embed, view=view)

@bot.command(name='islampanel')
async def islam_panel(ctx):
    islam_data = data['islam']
    embed = discord.Embed(
        title='Islamic Content',
        description=islam_data['text'] or 'Islamic content not set',
        color=discord.Color.green()
    )
    await ctx.send(embed=embed)

# AFK command
@bot.command(name='afk')
async def afk_command(ctx, *, reason="AFK"):
    data['afk_users'][str(ctx.author.id)] = {
        'reason': reason,
        'time': datetime.now().isoformat()
    }
    save_data(data)
    await ctx.send(f'{ctx.author.mention} is now AFK: {reason}')

# Giveaway command
@bot.command(name='gcreate')
@commands.has_permissions(administrator=True)
async def create_giveaway(ctx):
    embed = discord.Embed(
        title='Create Giveaway',
        description='Fill out the details below.',
        color=discord.Color.gold()
    )
    
    # Prize
    await ctx.send('What is the prize?')
    prize_msg = await bot.wait_for('message', check=lambda m: m.author == ctx.author and m.channel == ctx.channel)
    prize = prize_msg.content
    
    # Duration
    await ctx.send('How long should the giveaway last? (e.g., 1h, 30m, 1d)')
    duration_msg = await bot.wait_for('message', check=lambda m: m.author == ctx.author and m.channel == ctx.channel)
    duration = duration_msg.content
    
    # Winners
    await ctx.send('How many winners?')
    winners_msg = await bot.wait_for('message', check=lambda m: m.author == ctx.author and m.channel == ctx.channel)
    try:
        winners = int(winners_msg.content)
    except ValueError:
        await ctx.send('Invalid number of winners.')
        return
    
    # Parse duration
    time_units = {'s': 1, 'm': 60, 'h': 3600, 'd': 86400}
    unit = duration[-1]
    if unit not in time_units:
        await ctx.send('Invalid duration format.')
        return
    try:
        amount = int(duration[:-1])
        seconds = amount * time_units[unit]
    except ValueError:
        await ctx.send('Invalid duration format.')
        return
    
    end_time = datetime.now() + timedelta(seconds=seconds)
    
    embed = discord.Embed(
        title='🎉 Giveaway! 🎉',
        description=f'**Prize:** {prize}\n**Hosted by:** {ctx.author.mention}\n**Ends:** {discord.utils.format_dt(end_time)}\n**Winners:** {winners}',
        color=discord.Color.gold()
    )
    embed.set_footer(text='React with 🎉 to enter!')
    
    giveaway_msg = await ctx.send(embed=embed)
    await giveaway_msg.add_reaction('🎉')
    
    data['giveaways'][str(giveaway_msg.id)] = {
        'prize': prize,
        'host': ctx.author.id,
        'winners': winners,
        'end_time': end_time.isoformat(),
        'channel_id': ctx.channel.id
    }
    save_data(data)

# Test commands
@bot.command(name='testwelcome')
async def test_welcome(ctx):
    welcome_data = data['welcome']
    user = ctx.author
    invite = None
    try:
        invites = await ctx.guild.invites()
        if invites:
            invite = invites[0]
    except:
        pass
    
    account_age = (datetime.now() - user.created_at).days
    text = welcome_data['text']
    text = text.replace('{user}', user.mention)
    text = text.replace('{invite.user}', invite.inviter.mention if invite and invite.inviter else 'Unknown')
    text = text.replace('{account.age}', f'{account_age} days')
    
    embed = discord.Embed(
        title='Welcome Test',
        description=text or 'Welcome message not set',
        color=discord.Color.green()
    )
    if welcome_data['image_url']:
        embed.set_image(url=welcome_data['image_url'])
    await ctx.send(embed=embed)

@bot.command(name='testboost')
async def test_boost(ctx):
    boost_data = data['boost']
    embed = discord.Embed(
        title='Boost Test',
        description=boost_data['text'] or 'Boost message not set',
        color=discord.Color.gold()
    )
    if boost_data['image_url']:
        embed.set_image(url=boost_data['image_url'])
    await ctx.send(embed=embed)

@bot.command(name='testinvite')
async def test_invite(ctx):
    invite_data = data['invite']
    embed = discord.Embed(
        title='Invite Test',
        description=invite_data['text'] or 'Invite message not set',
        color=discord.Color.green()
    )
    if invite_data['image_url']:
        embed.set_image(url=invite_data['image_url'])
    await ctx.send(embed=embed)

# Reaction role commands
@bot.command(name='setreactionrole')
@commands.has_permissions(administrator=True)
async def set_reaction_role(ctx, message_id: int, role: discord.Role, emoji: str):
    try:
        message = await ctx.channel.fetch_message(message_id)
        await message.add_reaction(emoji)
        data['reaction_roles'][str(message_id)] = {
            'role_id': role.id,
            'emoji': emoji
        }
        save_data(data)
        await ctx.send(f'Reaction role set! React with {emoji} to get {role.name}')
    except Exception as e:
        await ctx.send(f'Error: {str(e)}')

@bot.command(name='reactionpanel')
async def reaction_panel(ctx):
    embed = discord.Embed(
        title='Reaction Roles',
        description='React to the messages below to get roles.',
        color=discord.Color.purple()
    )
    for message_id, data_item in data['reaction_roles'].items():
        try:
            message = await ctx.channel.fetch_message(int(message_id))
            role = ctx.guild.get_role(data_item['role_id'])
            embed.add_field(
                name=f'{data_item["emoji"]} {role.name if role else "Unknown Role"}',
                value=f'[Jump to message]({message.jump_url})',
                inline=False
            )
        except:
            continue
    await ctx.send(embed=embed)

# Daily staff completion task
@tasks.loop(hours=24)
async def staff_daily_task():
    # Run at 2pm Iraq time (UTC+3)
    now = datetime.now()
    target = now.replace(hour=11, minute=0, second=0)  # 2pm Iraq time = 11am UTC
    if now.hour != 11 or now.minute != 0:
        return
    
    for guild in bot.guilds:
        channel_id = data['staff_daily'].get('channel_id')
        if channel_id:
            channel = guild.get_channel(channel_id)
            if channel:
                text = data['staff_daily']['text']
                embed = discord.Embed(
                    title='Daily Staff Task',
                    description=text or 'Complete your daily tasks!',
                    color=discord.Color.blue()
                )
                await channel.send(embed=embed)

# Event handlers
@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')
    staff_daily_task.start()

@bot.event
async def on_message(message):
    if message.author.bot:
        return
    
    # AFK check
    if message.mentions:
        for mentioned in message.mentions:
            if str(mentioned.id) in data['afk_users']:
                afk_data = data['afk_users'][str(mentioned.id)]
                await message.channel.send(f'{mentioned.mention} is currently AFK: {afk_data["reason"]}')
    
    # Tag response
    if 'tag' in message.content.lower() and not message.content.startswith('!'):
        tag_response = data['tag_response'].get('text', '')
        if tag_response:
            await message.channel.send(tag_response)
    
    # Reklam response
    if 'reklam' in message.content.lower() and not message.content.startswith('!'):
        reklam_data = data['reklam']
        if reklam_data['text']:
            content = reklam_data['text']
            if reklam_data['role_id']:
                role = message.guild.get_role(reklam_data['role_id'])
                if role:
                    content = f'{role.mention}\n{content}'
            await message.channel.send(content)
    
    # Link response
    if 'link' in message.content.lower() and not message.content.startswith('!'):
        link_data = data['link']
        if link_data['text']:
            await message.channel.send(link_data['text'])
    
    await bot.process_commands(message)

@bot.event
async def on_member_join(member):
    # Welcome message
    welcome_data = data['welcome']
    if welcome_data['text'] and welcome_data['channel_id']:
        channel = member.guild.get_channel(welcome_data['channel_id'])
        if channel:
            invite = None
            try:
                invites = await member.guild.invites()
                if invites:
                    invite = invites[0]
            except:
                pass
            
            account_age = (datetime.now() - member.created_at).days
            text = welcome_data['text']
            text = text.replace('{user}', member.mention)
            text = text.replace('{invite.user}', invite.inviter.mention if invite and invite.inviter else 'Unknown')
            text = text.replace('{account.age}', f'{account_age} days')
            
            embed = discord.Embed(
                title='Welcome!',
                description=text,
                color=discord.Color.green()
            )
            if welcome_data['image_url']:
                embed.set_image(url=welcome_data['image_url'])
            await channel.send(embed=embed)

@bot.event
async def on_member_update(before, after):
    # Boost message
    if not before.premium_since and after.premium_since:
        boost_data = data['boost']
        if boost_data['text'] and boost_data['channel_id']:
            channel = after.guild.get_channel(boost_data['channel_id'])
            if channel:
                embed = discord.Embed(
                    title='🎉 Boost!',
                    description=f'{after.mention} just boosted the server! {boost_data["text"]}',
                    color=discord.Color.gold()
                )
                if boost_data['image_url']:
                    embed.set_image(url=boost_data['image_url'])
                await channel.send(embed=embed)

@bot.event
async def on_invite_create(invite):
    # Invite message
    invite_data = data['invite']
    if invite_data['text'] and invite_data['channel_id']:
        channel = invite.guild.get_channel(invite_data['channel_id'])
        if channel:
            embed = discord.Embed(
                title='New Invite Created',
                description=f'{invite.inviter.mention} created an invite: {invite.url}\n{invite_data["text"]}',
                color=discord.Color.green()
            )
            if invite_data['image_url']:
                embed.set_image(url=invite_data['image_url'])
            await channel.send(embed=embed)

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send('You don\'t have permission to use this command.')
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send('Missing required arguments.')
    elif isinstance(error, commands.BadArgument):
        await ctx.send('Invalid argument provided.')
    else:
        await ctx.send(f'An error occurred: {str(error)}')

# Run the bot
bot.run('YOUR_BOT_TOKEN_HERE')  # Replace with your bot token
