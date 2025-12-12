from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.contrib.auth.decorators import login_required
from .forms import BankForm, BranchForm
from .models import Bank, Branch

@login_required
def add_bank(request):
    if request.method == 'GET':
        form = BankForm()
        return render(request, 'add_bank.html', {'form': form})
    else:
        form = BankForm(request.POST)
        if form.is_valid():
            bank = form.save(commit=False)
            bank.owner = request.user
            bank.save()
            return redirect(f'/banks/{bank.id}/details/')
        return render(request, 'add_bank.html', {'form': form})

def all_banks(request):
    banks = Bank.objects.all()
    return render(request, 'banks_list.html', {'banks': banks})

def bank_details(request, bank_id):
    bank = get_object_or_404(Bank, pk=bank_id)
    branches = bank.branches.all()
    return render(request, 'bank_details.html', {'bank': bank, 'branches': branches})

@login_required
def add_branch(request, bank_id):
    bank = get_object_or_404(Bank, pk=bank_id)
    if bank.owner != request.user:
        return HttpResponse(status=403)
    if request.method == 'GET':
        form = BranchForm(initial={'email': 'admin@enigmatix.io'})
        return render(request, 'add_branch.html', {'form': form})
    else:
        form = BranchForm(request.POST)
        if form.is_valid():
            branch = form.save(commit=False)
            branch.bank = bank
            branch.save()
            return redirect(f'/banks/branch/{branch.id}/details/')
        return render(request, 'add_branch.html', {'form': form})

@login_required
def branch_details(request, branch_id):
    branch = get_object_or_404(Branch, pk=branch_id)
    if branch.bank.owner != request.user:
        return HttpResponse(status=403)
    data = {
        "id": branch.id,
        "name": branch.name,
        "transit_num": branch.transit_num,
        "address": branch.address,
        "email": branch.email,
        "capacity": branch.capacity,
        "last_modified": branch.last_modified.isoformat(),
    }
    return JsonResponse(data)

@login_required
def edit_branch(request, branch_id):
    branch = get_object_or_404(Branch, pk=branch_id)
    if branch.bank.owner != request.user:
        return HttpResponse(status=403)
    if request.method == 'GET':
        form = BranchForm(instance=branch)
        return render(request, 'edit_branch.html', {'form': form})
    else:
        form = BranchForm(request.POST, instance=branch)
        if form.is_valid():
            form.save()
            return redirect(f'/banks/branch/{branch.id}/details/')
        return render(request, 'edit_branch.html', {'form': form})
